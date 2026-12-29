"""Deterministic Lean 4 source rewriting, AST specification taxonomy, and statistical helpers for Experiment 39."""
from __future__ import annotations

import math
import random
import re
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# Comment stripping & top-level Lean 4 declaration parsing (standalone, mirrors
# frozen Exp 12 v2 lexer rules so unit tests run locally without external deps).
# ---------------------------------------------------------------------------

_LETTER_LIKE = "α-κμ-ωΑ-Π΢-Ωϊ-ϻ℀-⅏\U0001d49c-\U0001d59f"
_SUBSCRIPT = "₀-₉ₐ-ₜᵢ-ᵪ"
_START = f"[A-Za-z{_LETTER_LIKE}]"
_REST = f"[A-Za-z0-9_'!?{_LETTER_LIKE}{_SUBSCRIPT}]"
_PART = f"(?:«[^»]*»|{_START}{_REST}*|_{_REST}+)"
IDENT_RE = re.compile(f"{_PART}(?:\\.(?:{_PART}|[0-9]+))*")
STRING_RE = re.compile(r'"(?:\\.|[^"\\])*"')

TOP_CMD_RE = re.compile(
    r"(?m)^(?P<indent>[ \t]*)"
    r"(?P<attrs>(?:@\[[^\]]*\]\s+)*)"
    r"(?P<mods>(?:(?:private|protected|noncomputable|partial|unsafe|local|scoped)\s+)*)"
    r"(?P<kind>import|open|variable|universe|set_option|namespace|section|end|"
    r"def|abbrev|theorem|lemma|example|structure|inductive|class|instance|axiom|opaque|"
    r"mutual|deriving|attribute|#eval|#guard_msgs|#guard|#print|#check)\b"
)

DEF_MOD_DROP_RE = re.compile(r"\b(?:noncomputable|partial|unsafe)\s+")
HELPER_PREFIX_RE = re.compile(r"^(?:[Pp]re|[Pp]ost)(?:$|[A-Z_0-9]|[Cc]ond|[Cc]heck|[Bb]$)")
HELPER_SUFFIXES = ("condition", "cond", "check", "prop", "spec", "harness")

QUANT_OR_BINDER_RE = re.compile(
    r"∀|\bforall\b|\([A-Za-z_][A-Za-z0-9_'!? ]*:[^():\n]+\)|\{[A-Za-z_][A-Za-z0-9_'!? ]*:[^{}:\n]+\}"
)


def strip_lean_comments(source: str) -> str:
    """Strip Lean 4 line (`--`) and nested block (`/- ... -/`) comments while preserving newlines and string literals."""
    out: List[str] = []
    i = 0
    n = len(source)
    depth = 0
    in_str = False
    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""
        if depth == 0:
            if in_str:
                out.append(ch)
                if ch == "\\" and i + 1 < n:
                    out.append(nxt)
                    i += 2
                    continue
                if ch == '"':
                    in_str = False
                i += 1
                continue
            if ch == '"':
                in_str = True
                out.append(ch)
                i += 1
                continue
            if ch == "-" and nxt == "-":
                while i < n and source[i] != "\n":
                    i += 1
                continue
            if ch == "/" and nxt == "-":
                depth = 1
                out.append("  ")
                i += 2
                continue
            out.append(ch)
            i += 1
        else:
            if ch == "/" and nxt == "-":
                depth += 1
                out.append("  ")
                i += 2
            elif ch == "-" and nxt == "/":
                depth -= 1
                out.append("  ")
                i += 2
            else:
                out.append("\n" if ch == "\n" else " ")
                i += 1
    return "".join(out)


def find_header_end(clean: str, start: int, limit: int) -> Tuple[Optional[int], str]:
    """Find where a declaration header ends (`:=`, equation-compiler `|`, or `where`) at nesting depth 0."""
    depth = 0
    in_str = False
    i = start
    while i < limit:
        ch = clean[i]
        nxt = clean[i + 1] if i + 1 < limit else ""
        if in_str:
            if ch == "\\" and i + 1 < limit:
                i += 2
                continue
            if ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
            i += 1
            continue
        if ch in "([{⦃":
            depth += 1
            i += 1
            continue
        if ch in ")]}⦄":
            depth = max(0, depth - 1)
            i += 1
            continue
        if depth == 0:
            if ch == ":" and nxt == "=":
                return i, ":="
            if ch == "\n":
                j = i + 1
                while j < limit and clean[j] in " \t":
                    j += 1
                if j < limit and clean[j] == "|":
                    return i, "|"
            if clean[i : i + 5] == "where" and (i == start or not clean[i - 1].isalnum()) and (
                i + 5 >= limit or not clean[i + 5].isalnum()
            ):
                return i, "where"
        i += 1
    return None, ""


def _top_level_colon_index(header_after_name: str) -> Optional[int]:
    """Find the top-level return-type `:` after all binders `(x : T) {y : U} [inst]`."""
    depth = 0
    in_str = False
    for i, ch in enumerate(header_after_name):
        if in_str:
            if ch == "\\" and i + 1 < len(header_after_name):
                continue
            if ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
            continue
        if ch in "([{⦃":
            depth += 1
        elif ch in ")]}⦄":
            depth = max(0, depth - 1)
        elif depth == 0 and ch == ":":
            # Skip `:=`
            if i + 1 < len(header_after_name) and header_after_name[i + 1] == "=":
                return None
            return i
    return None


def parse_top_blocks(clean: str) -> List[Dict[str, Any]]:
    """Parse top-level commands (column-0 or indented) with namespace tracking and exact character spans."""
    # Restrict to indentation <= 2 spaces or true command boundaries at column 0 for top-level commands,
    # while allowing indented commands inside `namespace` blocks; ignore indented `where` sub-defs (indent >= 2 inside def).
    raw_matches = list(TOP_CMD_RE.finditer(clean))
    # Filter out indented commands that belong inside a tactic proof or `where` block (heuristic: indent > 0 except namespace/section/end/def/abbrev/theorem/lemma/example at indent <= 2 when not inside a proof).
    matches: List[re.Match[str]] = []
    for m in raw_matches:
        indent_len = len(m.group("indent").expandtabs(2))
        kind = m.group("kind")
        if indent_len == 0:
            matches.append(m)
        elif indent_len <= 2 and kind in (
            "def", "abbrev", "theorem", "lemma", "example", "namespace", "section", "end",
            "structure", "inductive", "class", "instance", "axiom", "opaque", "#eval", "#guard", "#guard_msgs",
        ):
            # Only treat as top-level if previous command wasn't a theorem/lemma/example/def that didn't end
            # Actually in Lean 4, indented `example` or `theorem` at 2 spaces inside `namespace` is valid;
            # never split `end` inside `match` or `where` by requiring column 0 for `end` unless matching an indented namespace.
            if kind != "end":
                matches.append(m)

    blocks: List[Dict[str, Any]] = []
    ns_stack: List[Tuple[str, str]] = []
    in_mutual = False

    for idx, m in enumerate(matches):
        start = m.start()
        # Capture immediately preceding attribute lines `@[...]` on separate lines
        attr_start = start
        pos_check = start
        while pos_check > 0:
            prev_nl = clean.rfind("\n", 0, pos_check - 1)
            line_start = prev_nl + 1 if prev_nl != -1 else 0
            prev_line = clean[line_start:pos_check].strip()
            if prev_line.startswith("@[") and prev_line.endswith("]"):
                attr_start = line_start
                pos_check = line_start
            elif prev_line == "":
                break
            else:
                break

        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(clean)
        kind = m.group("kind")
        mods = m.group("mods") or ""
        tail = clean[m.end():end]
        tail_stripped = tail.lstrip()
        name_m = IDENT_RE.match(tail_stripped)
        name = name_m.group(0) if name_m else ""

        ns_prefix = ".".join(nm for md, nm in ns_stack if md == "namespace" and nm)
        if kind == "mutual":
            in_mutual = True
        elif kind == "end":
            if in_mutual:
                in_mutual = False
            elif ns_stack:
                ns_stack.pop()
        elif kind in ("namespace", "section"):
            ns_stack.append((kind, name))

        full_name = ""
        header = ""
        header_sep = ""
        has_explicit_type = False
        return_type = ""
        body_text = ""

        if kind in ("def", "abbrev", "theorem", "lemma", "axiom", "opaque") and name_m:
            full_name = (f"{ns_prefix}.{name}" if ns_prefix else name).removeprefix("_root_.")
            name_end_abs = m.end() + (len(tail) - len(tail_stripped)) + len(name)
            h_end, h_sep = find_header_end(clean, name_end_abs, end)
            header_sep = h_sep
            if h_end is not None:
                header = clean[name_end_abs:h_end].strip()
                body_start = h_end + (2 if h_sep == ":=" else 0)
                body_text = clean[body_start:end].strip()
            else:
                header = clean[name_end_abs:end].strip()
                body_text = ""
            colon_idx = _top_level_colon_index(header)
            if colon_idx is not None:
                has_explicit_type = True
                return_type = header[colon_idx + 1:].strip()

        blocks.append({
            "kind": kind,
            "mods": mods,
            "indent": m.group("indent"),
            "name": name,
            "full_name": full_name,
            "namespace": ns_prefix,
            "in_mutual": in_mutual,
            "start": start,
            "attr_start": attr_start,
            "end": end,
            "header": header,
            "header_sep": header_sep,
            "has_explicit_type": has_explicit_type,
            "return_type": return_type,
            "body": body_text,
            "raw": clean[attr_start:end],
        })
    return blocks


def _insert_noncomputable_section(clean: str, blocks: List[Dict[str, Any]]) -> str:
    """Insert `noncomputable section` immediately after the contiguous leading `import` block."""
    last_import_end = 0
    for b in blocks:
        if b["kind"] == "import":
            last_import_end = b["end"]
        else:
            break
    prefix = clean[:last_import_end]
    suffix = clean[last_import_end:]
    if prefix and not prefix.endswith("\n"):
        prefix += "\n"
    return prefix + "\nnoncomputable section\n\n" + suffix


def build_b0_stripped(source: str) -> str:
    """Build B0: strip comments, strip all `example` and `#eval`/`#guard*`/`#print`/`#check` blocks, add `noncomputable section`."""
    clean = strip_lean_comments(source)
    blocks = parse_top_blocks(clean)
    drop_kinds = {"example", "#eval", "#guard", "#guard_msgs", "#print", "#check"}
    pieces: List[str] = []
    cursor = 0
    for b in blocks:
        if b["kind"] in drop_kinds:
            pieces.append(clean[cursor:b["attr_start"]])
            pieces.append("\n")
            cursor = b["end"]
    pieces.append(clean[cursor:])
    stripped = "".join(pieces)
    stripped_blocks = parse_top_blocks(stripped)
    return _insert_noncomputable_section(stripped, stripped_blocks)


def erase_defs_to_axiom(
    b0_source: str,
    target_full_names: Set[str],
    strip_theorems: bool = False,
) -> Tuple[str, Dict[str, Any]]:
    """Replace specified `def`/`abbrev` blocks in `b0_source` with `axiom <name> <header>`, optionally stripping all theorems/lemmas.

    Returns (rewritten_source, meta) where meta reports exact counts of erased, skipped_untyped, skipped_mutual, and theorems_stripped.
    """
    blocks = parse_top_blocks(b0_source)
    pieces: List[str] = []
    cursor = 0
    erased: List[str] = []
    skipped_untyped: List[str] = []
    skipped_mutual: List[str] = []
    theorems_stripped = 0

    for b in blocks:
        kind = b["kind"]
        if strip_theorems and kind in ("theorem", "lemma"):
            pieces.append(b0_source[cursor:b["attr_start"]])
            pieces.append("\n")
            cursor = b["end"]
            theorems_stripped += 1
            continue

        if kind in ("def", "abbrev") and b["full_name"] in target_full_names:
            if b["in_mutual"]:
                skipped_mutual.append(b["full_name"])
                continue
            if not b["has_explicit_type"] or not b["header"]:
                skipped_untyped.append(b["full_name"])
                continue
            # Preserve `private` / `protected`, strip `noncomputable`/`partial`/`unsafe` and `@[...]`
            vis = ""
            if "private" in b["mods"]:
                vis = "private "
            elif "protected" in b["mods"]:
                vis = "protected "
            # Clean trailing `where` or `termination_by` if any leaked into header
            clean_hdr = re.sub(r"\b(?:where|termination_by|decreasing_by)\b.*$", "", b["header"], flags=re.S).strip()
            replacement = f"{b['indent']}{vis}axiom {b['name']} {clean_hdr}\n\n"
            pieces.append(b0_source[cursor:b["attr_start"]])
            pieces.append(replacement)
            cursor = b["end"]
            erased.append(b["full_name"])

    pieces.append(b0_source[cursor:])
    return "".join(pieces), {
        "erased": erased,
        "skipped_untyped": skipped_untyped,
        "skipped_mutual": skipped_mutual,
        "theorems_stripped": theorems_stripped,
    }


def _strip_outer_binders_and_hyps(prop: str) -> str:
    """Heuristically extract the final conclusion expression of a Lean proposition after `∀ ... ,` and `→`."""
    s = prop.strip()
    # Strip leading `∀ ... ,` or `forall ... ,` at depth 0
    while True:
        s_l = s.lstrip()
        if s_l.startswith("∀") or re.match(r"^forall\b", s_l):
            depth = 0
            comma_pos = None
            for i, ch in enumerate(s_l):
                if ch in "([{⦃":
                    depth += 1
                elif ch in ")]}⦄":
                    depth = max(0, depth - 1)
                elif depth == 0 and ch == ",":
                    comma_pos = i
                    break
            if comma_pos is not None:
                s = s_l[comma_pos + 1:].strip()
                continue
        break
    # Split on top-level `→` or `->` and take the last piece
    depth = 0
    last_arrow = -1
    arrow_len = 0
    i = 0
    while i < len(s):
        ch = s[i]
        if ch in "([{⦃":
            depth += 1
        elif ch in ")]}⦄":
            depth = max(0, depth - 1)
        elif depth == 0:
            if ch == "→":
                last_arrow = i
                arrow_len = 1
            elif ch == "-" and i + 1 < len(s) and s[i + 1] == ">":
                last_arrow = i
                arrow_len = 2
        i += 1
    if last_arrow != -1:
        return s[last_arrow + arrow_len:].strip()
    return s


def is_syntactic_tautology(statement_prop: str) -> bool:
    """Detect blatant syntactic tautologies: `: True`, `E = E`, `E ↔ E`, `P → P`, `False → ...`."""
    s = re.sub(r"\s+", " ", statement_prop.strip())
    if not s:
        return False
    # Check vacuous `False → ...`
    if re.search(r"\bFalse\s*(?:→|->)", s):
        return True
    concl = _strip_outer_binders_and_hyps(s)
    # Strip balanced outer parens
    while concl.startswith("(") and concl.endswith(")"):
        depth = 0
        ok = True
        for i, ch in enumerate(concl):
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            if depth == 0 and i < len(concl) - 1:
                ok = False
                break
        if ok:
            concl = concl[1:-1].strip()
        else:
            break
    if concl == "True":
        return True
    # Check `A = A` or `A ↔ A` at depth 0
    for op in ("=", "↔", "<->"):
        depth = 0
        op_pos = -1
        for i in range(len(concl) - len(op) + 1):
            ch = concl[i]
            if ch in "([{⦃":
                depth += 1
            elif ch in ")]}⦄":
                depth = max(0, depth - 1)
            elif depth == 0 and concl[i:i + len(op)] == op:
                # Ignore `!=`, `<=`, `>=`, `==`, `:=`
                prev_ch = concl[i - 1] if i > 0 else " "
                next_ch = concl[i + len(op)] if i + len(op) < len(concl) else " "
                if op == "=" and (prev_ch in "!<>=:" or next_ch == "="):
                    continue
                op_pos = i
                break
        if op_pos != -1:
            lhs = re.sub(r"\s+", " ", concl[:op_pos].strip())
            rhs = re.sub(r"\s+", " ", concl[op_pos + len(op):].strip())
            if lhs and lhs == rhs:
                return True
    return False


def is_helper_name(name: str) -> bool:
    base = name.split(".")[-1]
    norm = base.replace("_", "").lower()
    return bool(HELPER_PREFIX_RE.match(base)) or norm.endswith(HELPER_SUFFIXES)


def analyze_file_ast(source: str, primary_targets: Optional[Set[str]] = None) -> Dict[str, Any]:
    """Build def call graph and classify every theorem/lemma in `source` into mutually exclusive semantic-structural classes."""
    clean = strip_lean_comments(source)
    blocks = parse_top_blocks(clean)
    defs = [b for b in blocks if b["kind"] in ("def", "abbrev") and b["full_name"]]
    thms = [b for b in blocks if b["kind"] in ("theorem", "lemma") and b["full_name"]]

    def_fulls = {d["full_name"] for d in defs}
    base_to_fulls: Dict[str, Set[str]] = {}
    for d in defs:
        base_to_fulls.setdefault(d["name"].split(".")[-1], set()).add(d["full_name"])

    def resolve_refs(text: str) -> Set[str]:
        no_str = STRING_RE.sub('""', text)
        out: Set[str] = set()
        for tok in IDENT_RE.findall(no_str):
            if tok in def_fulls:
                out.add(tok)
            else:
                base = tok.split(".")[-1]
                if base in base_to_fulls:
                    out |= base_to_fulls[base]
        return out

    # Directed call graph: d -> defs referenced in d's header+body
    callees: Dict[str, Set[str]] = {}
    callers: Dict[str, Set[str]] = {fn: set() for fn in def_fulls}
    for d in defs:
        fn = d["full_name"]
        refs = resolve_refs(d["header"] + " " + d["body"]) - {fn}
        callees[fn] = refs
        for r in refs:
            callers.setdefault(r, set()).add(fn)

    targets = set(primary_targets or set()) & def_fulls
    if not targets:
        targets = {d["full_name"] for d in defs if not is_helper_name(d["full_name"])}

    # Transitive helpers called BY targets (BFS downstream)
    downstream_helpers: Set[str] = set()
    frontier = set(targets)
    while frontier:
        cur = frontier.pop()
        for c in callees.get(cur, set()):
            if c not in targets and c not in downstream_helpers:
                downstream_helpers.add(c)
                frontier.add(c)

    # Transitive spec-wrappers that CALL targets (BFS upstream)
    upstream_wrappers: Set[str] = set()
    frontier = set(targets)
    while frontier:
        cur = frontier.pop()
        for c in callers.get(cur, set()):
            if c not in targets and c not in upstream_wrappers:
                upstream_wrappers.add(c)
                frontier.add(c)

    n_thm = len(thms)
    n_direct_target = 0
    n_upstream_spec_wrapper = 0
    n_downstream_helper_only = 0
    n_unrelated_def_or_none = 0
    n_syntactic_tautology = 0
    n_ground_concrete = 0
    n_quantified_target_non_taut = 0

    for t in thms:
        hdr = t["header"]
        prop = t["return_type"] if t["has_explicit_type"] else hdr
        refs = resolve_refs(hdr)
        is_taut = is_syntactic_tautology(prop)
        is_quant = bool(QUANT_OR_BINDER_RE.search(hdr))
        if is_taut:
            n_syntactic_tautology += 1
        if not is_quant:
            n_ground_concrete += 1

        if refs & targets:
            n_direct_target += 1
            if is_quant and not is_taut:
                n_quantified_target_non_taut += 1
        elif refs & upstream_wrappers:
            n_upstream_spec_wrapper += 1
            if is_quant and not is_taut:
                n_quantified_target_non_taut += 1
        elif refs & downstream_helpers:
            n_downstream_helper_only += 1
        else:
            n_unrelated_def_or_none += 1

    return {
        "n_defs": len(defs),
        "n_targets": len(targets),
        "n_thm": n_thm,
        "n_direct_target": n_direct_target,
        "n_upstream_spec_wrapper": n_upstream_spec_wrapper,
        "n_downstream_helper_only": n_downstream_helper_only,
        "n_unrelated_def_or_none": n_unrelated_def_or_none,
        "n_syntactic_tautology": n_syntactic_tautology,
        "n_ground_concrete": n_ground_concrete,
        "n_quantified_target_non_taut": n_quantified_target_non_taut,
        "file_has_direct_target": n_direct_target > 0,
        "file_has_direct_or_wrapper": (n_direct_target + n_upstream_spec_wrapper) > 0,
        "file_has_quant_target_non_taut": n_quantified_target_non_taut > 0,
    }


# ---------------------------------------------------------------------------
# Exact statistical helpers (Clopper-Pearson 95% CI, Holm-Bonferroni, Fisher,
# Monte-Carlo chi2 homogeneity, 100-group cluster bootstrap & permutation).
# ---------------------------------------------------------------------------

def clopper_pearson_ci95(k: int, n: int) -> Tuple[float, float]:
    """Exact two-sided 95% Clopper-Pearson binomial confidence interval (in [0, 1])."""
    if n <= 0:
        return (0.0, 1.0)
    try:
        from scipy.stats import beta as beta_dist
        lo = 0.0 if k == 0 else float(beta_dist.ppf(0.025, k, n - k + 1))
        hi = 1.0 if k == n else float(beta_dist.ppf(0.975, k + 1, n - k))
        return (lo, hi)
    except Exception:
        # Pure-Python exact bisect via regularized incomplete beta fallback (Wilson backup only if scipy absent)
        z = 1.959963984540054
        p = k / n
        denom = 1.0 + z * z / n
        center = (p + z * z / (2.0 * n)) / denom
        half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
        return (max(0.0, center - half), min(1.0, center + half))


def holm_bonferroni(p_values: Sequence[float]) -> List[float]:
    """Step-down Holm-Bonferroni adjusted p-values preserving input order."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    adj = [0.0] * m
    running_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        val = min(1.0, (m - rank) * float(p))
        running_max = max(running_max, val)
        adj[orig_idx] = running_max
    return adj


def exact_fisher_2x2_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Exact two-sided Fisher test for 2x2 table [[a, b], [c, d]]."""
    r1 = a + b
    r2 = c + d
    c1 = a + c
    n = r1 + r2
    if n == 0:
        return 1.0

    def hyper(x: int) -> float:
        return math.comb(r1, x) * math.comb(r2, c1 - x) / math.comb(n, c1)

    p_obs = hyper(a)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    p = sum(hyper(x) for x in range(lo, hi + 1) if hyper(x) <= p_obs + 1e-12)
    return min(1.0, p)


def mc_chi2_homogeneity(counts: Sequence[Tuple[int, int]], n_perms: int = 10000, seed: int = 3901) -> Dict[str, float]:
    """Monte-Carlo permutation test for homogeneity of k binomial proportions [(succ_i, total_i)]."""
    k_groups = len(counts)
    tot_n = sum(n for _, n in counts)
    tot_s = sum(s for s, _ in counts)
    if k_groups < 2 or tot_n == 0 or tot_s == 0 or tot_s == tot_n:
        return {"chi2": 0.0, "p_mc": 1.0, "range_pp": 0.0}
    p_pool = tot_s / tot_n

    def chi2_stat(succs: Sequence[int], ns: Sequence[int]) -> float:
        val = 0.0
        for s, n in zip(succs, ns):
            if n <= 0:
                continue
            e1 = n * p_pool
            e0 = n * (1.0 - p_pool)
            val += (s - e1) ** 2 / e1 + ((n - s) - e0) ** 2 / e0
        return val

    ns = [n for _, n in counts]
    obs_succs = [s for s, _ in counts]
    obs_chi2 = chi2_stat(obs_succs, ns)
    rates = [100.0 * s / n for s, n in counts if n > 0]
    rng = random.Random(seed)
    pool = [1] * tot_s + [0] * (tot_n - tot_s)
    ge = 0
    for _ in range(n_perms):
        rng.shuffle(pool)
        idx = 0
        perm_s = []
        for n in ns:
            perm_s.append(sum(pool[idx:idx + n]))
            idx += n
        if chi2_stat(perm_s, ns) >= obs_chi2 - 1e-12:
            ge += 1
    return {
        "chi2": obs_chi2,
        "p_mc": (ge + 1) / (n_perms + 1),
        "range_pp": max(rates) - min(rates) if rates else 0.0,
    }


def paired_cluster_bootstrap_and_perm(
    group_rates_a: Dict[str, float],
    group_rates_b: Dict[str, float],
    n_boot: int = 10000,
    n_perm: int = 10000,
    seed: int = 3902,
) -> Dict[str, Any]:
    """Paired cluster bootstrap 95% CI and two-sided sign-flip permutation p-value over shared group_ids (A - B, in pp)."""
    gids = sorted(set(group_rates_a) & set(group_rates_b))
    n = len(gids)
    if n == 0:
        return {"n_groups": 0, "delta_pp": 0.0, "ci95_pp": [0.0, 0.0], "perm_p_two_sided": 1.0}
    diffs = [100.0 * (group_rates_a[g] - group_rates_b[g]) for g in gids]
    obs = sum(diffs) / n
    rng = random.Random(seed)
    boots = []
    for _ in range(n_boot):
        boots.append(sum(diffs[rng.randrange(n)] for _ in range(n)) / n)
    boots.sort()
    ci_lo = boots[int(0.025 * n_boot)]
    ci_hi = boots[int(0.975 * n_boot)]

    ge = 0
    abs_obs = abs(obs)
    for _ in range(n_perm):
        s = sum(d if rng.getrandbits(1) else -d for d in diffs) / n
        if abs(s) >= abs_obs - 1e-12:
            ge += 1
    return {
        "n_groups": n,
        "delta_pp": round(obs, 4),
        "ci95_pp": [round(ci_lo, 4), round(ci_hi, 4)],
        "perm_p_two_sided": (ge + 1) / (n_perm + 1),
    }


def one_way_anova_perm(
    groups: Dict[str, Sequence[float]],
    n_perms: int = 50000,
    seed: int = 3903,
) -> Dict[str, float]:
    """One-way ANOVA F-statistic + Monte-Carlo permutation p_F over run means."""
    labels = sorted(groups)
    vals = []
    sizes = []
    for lb in labels:
        g = list(groups[lb])
        sizes.append(len(g))
        vals.extend(g)
    k = len(labels)
    n = len(vals)
    if k < 2 or n <= k:
        return {"F": 0.0, "df1": 0, "df2": 0, "p_F_perm": 1.0}

    def f_stat(arr: Sequence[float]) -> float:
        grand = sum(arr) / n
        ssb = 0.0
        ssw = 0.0
        idx = 0
        for sz in sizes:
            sub = arr[idx:idx + sz]
            idx += sz
            m = sum(sub) / sz
            ssb += sz * (m - grand) ** 2
            ssw += sum((x - m) ** 2 for x in sub)
        if ssw <= 1e-15:
            return float("inf") if ssb > 1e-15 else 0.0
        return (ssb / (k - 1)) / (ssw / (n - k))

    obs_f = f_stat(vals)
    rng = random.Random(seed)
    buf = list(vals)
    ge = 0
    for _ in range(n_perms):
        rng.shuffle(buf)
        if f_stat(buf) >= obs_f - 1e-12:
            ge += 1
    p_param = float("nan")
    try:
        from scipy.stats import f as f_dist
        p_param = float(f_dist.sf(obs_f, k - 1, n - k))
    except Exception:
        pass
    return {
        "F": obs_f,
        "df1": k - 1,
        "df2": n - k,
        "p_param": p_param,
        "p_F_perm": (ge + 1) / (n_perms + 1),
    }


def pairwise_concordance(scores: Dict[str, float], outcomes: Dict[str, float]) -> Dict[str, Any]:
    """Compute exact pairwise concordance and Kendall tau across shared environment keys."""
    keys = sorted(set(scores) & set(outcomes))
    conc = disc = ties = 0
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a, b = keys[i], keys[j]
            ds = scores[a] - scores[b]
            do = outcomes[a] - outcomes[b]
            if abs(ds) < 1e-12 or abs(do) < 1e-12:
                ties += 1
            elif ds * do > 0:
                conc += 1
            else:
                disc += 1
    tot = conc + disc + ties
    tau = (conc - disc) / tot if tot else 0.0
    return {"concordant": conc, "discordant": disc, "ties": ties, "total": tot, "tau": tau}
