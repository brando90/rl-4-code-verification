"""TLDR: Write train_e26.py = Exp 25 train_e25.py (left untouched) + (i) any train-set size, (ii) a cumulative generated-token budget with checkpoints at the first update crossing C/2 and C, then stop. Asserts every patch anchor exists."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
P = [
 ('        if len(self.task_ids) != 539:\n            raise RuntimeError(f"expected 539 train tasks, found {len(self.task_ids)}")',
  '        if len(self.task_ids) < 8:  # Exp 26: cells are subsets of the 539 D-013 train tasks\n            raise RuntimeError(f"too few train tasks: {len(self.task_ids)}")'),
 ('            self.state["update"] = update\n            self.state["gpu_seconds"] += now() - t_up\n',
  '            self.state["update"] = update\n            self.state["gpu_seconds"] += now() - t_up\n            self.state["e26_gen_tokens"] = int(self.state.get("e26_gen_tokens", 0)) + int(entry["generated_tokens"])\n            entry["e26_gen_tokens_total"] = self.state["e26_gen_tokens"]\n'),
 ('            if update in a.save_at or update % a.full_state_every == 0 or update == a.updates:\n                self.save_state(update, weights_only=(update not in a.save_at and update % a.full_state_every != 0))\n',
  '            if update in a.save_at or update % a.full_state_every == 0 or update == a.updates:\n                self.save_state(update, weights_only=(update not in a.save_at and update % a.full_state_every != 0))\n'
  '            if a.token_budget and not self.state.get("e26_half_update") and self.state["e26_gen_tokens"] >= a.token_budget // 2:\n'
  '                self.save_state(update, weights_only=True); self.state["e26_half_update"] = update\n'
  '                (self.run / "HALF_DONE.json").write_text(json.dumps({"update": update, "gen_tokens": self.state["e26_gen_tokens"], "ckpt": f"ckpt_u{update:03d}"}) + "\\n")\n'
  '                self.save_state(update)\n'
  '            if a.token_budget and self.state["e26_gen_tokens"] >= a.token_budget:\n'
  '                self.save_state(update)\n'
  '                (self.run / "BUDGET_DONE.json").write_text(json.dumps({"update": update, "gen_tokens": self.state["e26_gen_tokens"], "budget": a.token_budget, "ckpt": f"ckpt_u{update:03d}"}) + "\\n")\n'
  '                jsonl_append(self.log_path, {"update": update, "event": "e26 token budget reached", "gen_tokens": self.state["e26_gen_tokens"]})\n'
  '                break\n'),
 ('    ap.add_argument("--updates", type=int, default=UPDATES)\n',
  '    ap.add_argument("--updates", type=int, default=UPDATES)\n    ap.add_argument("--token-budget", type=int, default=0, help="Exp 26: stop at the first update whose cumulative generated tokens reach this; checkpoint at C/2 too")\n'),
]
for a, b in P:
    assert s.count(a) == 1, f"anchor not unique/found: {a[:70]!r}"
    s = s.replace(a, b)
open(dst, "w").write(s)
print("wrote", dst)
