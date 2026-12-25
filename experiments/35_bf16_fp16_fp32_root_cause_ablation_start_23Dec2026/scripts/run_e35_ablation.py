#!/usr/bin/env python3
"""Exp 35: Mechanistic root-cause ablation of bf16 vs fp16 mismatch against exact fp32 ground truth.

For each model, runs three vLLM rollouts on the same 16 prompts x G=4 (64 seqs, max 256 tok):
  (A) vLLM bf16 (CUDA graphs ON)  -> rescored in PyTorch bf16(sdpa), bf16(eager), and fp32(eager)
  (B) vLLM bf16 (enforce_eager=T) -> rescored in PyTorch bf16(sdpa), bf16(eager), and fp32(eager)
  (C) vLLM fp16 (CUDA graphs ON)  -> rescored in PyTorch fp16(sdpa), fp16(eager), and fp32(eager)
Computes pairwise gate_share (outside_support + |delta| > 0.05), mean/p99/max abs diff, and
first-half vs second-half token-position error to isolate mantissa rounding vs backend/graph effects.
"""
import argparse, gc, json, os, time
from pathlib import Path
import numpy as np
import torch


def truncated_logprobs(logits: torch.Tensor, token_ids: torch.Tensor,
                       temperature: float, top_k: int, top_p: float):
    z = logits.float() / temperature
    k = min(top_k, z.shape[-1]) if top_k and top_k > 0 else z.shape[-1]
    topv, topi = torch.topk(z, k, dim=-1)
    probs = torch.softmax(topv, dim=-1)
    csum = torch.cumsum(probs, dim=-1)
    keep = (csum - probs) < top_p
    keep[:, 0] = True
    kept_probs = probs * keep.to(probs.dtype)
    denom = kept_probs.sum(dim=-1, keepdim=True).clamp(min=1e-12)
    norm_probs = kept_probs / denom
    matches = (topi == token_ids[:, None]) & keep
    in_support = matches.any(dim=-1)
    matched_p = (norm_probs * matches.to(norm_probs.dtype)).sum(dim=-1).clamp(min=1e-12)
    return torch.log(matched_p), in_support


def build_prompts(n: int = 16):
    base_tasks = [
        ("is_even", "def is_even(n: int) -> bool:\n    return n % 2 == 0"),
        ("max_two", "def max_two(a: int, b: int) -> int:\n    return a if a >= b else b"),
        ("abs_val", "def abs_val(x: int) -> int:\n    return x if x >= 0 else -x"),
        ("sum_list", "def sum_list(xs: list[int]) -> int:\n    return sum(xs)"),
        ("rev_list", "def rev_list(xs: list[int]) -> list[int]:\n    return list(reversed(xs))"),
        ("clamp", "def clamp(x: int, lo: int, hi: int) -> int:\n    return max(lo, min(hi, x))"),
        ("is_sorted", "def is_sorted(xs: list[int]) -> bool:\n    return all(xs[i] <= xs[i+1] for i in range(len(xs)-1))"),
        ("factorial", "def factorial(n: int) -> int:\n    r = 1\n    for i in range(1, n+1): r *= i\n    return r"),
    ]
    out = []
    for i in range(n):
        name, code = base_tasks[i % len(base_tasks)]
        v = i // len(base_tasks)
        out.append(
            f"Translate the following Python function `{name}_v{v}` into Lean 4, "
            f"including executable `example` tests and formal `theorem` proofs of correctness:\n\n"
            f"```python\n{code}\n```\n\nProvide a complete Lean 4 file:\n```lean\n"
        )
    return out


def sample_vllm(model_path: str, prompts: list[str], dtype_str: str, enforce_eager: bool,
                samples: int, max_tokens: int, gpu_util: float, seed: int):
    from vllm import LLM, SamplingParams
    t0 = time.time()
    llm = LLM(
        model=model_path,
        dtype=dtype_str,
        tensor_parallel_size=1,
        gpu_memory_utilization=gpu_util,
        max_model_len=2048,
        enforce_eager=enforce_eager,
        logprobs_mode="processed_logprobs",
        trust_remote_code=False,
    )
    sp = SamplingParams(
        n=samples, temperature=0.6, top_p=0.95, top_k=20,
        max_tokens=max_tokens, logprobs=0, seed=seed,
    )
    outs = llm.generate(prompts, sp)
    seqs = []
    for req in outs:
        p_ids = list(req.prompt_token_ids)
        for o in req.outputs:
            t_ids = list(o.token_ids)
            lps = []
            for tid, lp_dict in zip(t_ids, o.logprobs):
                lps.append(float(lp_dict[tid].logprob))
            seqs.append((p_ids, t_ids, lps))
    dt = time.time() - t0
    del llm
    gc.collect()
    torch.cuda.empty_cache()
    return seqs, round(dt, 2)


@torch.no_grad()
def score_torch(model_path: str, seqs, dtype_str: str, attn_impl: str):
    from transformers import AutoModelForCausalLM
    dt_map = {"bfloat16": torch.bfloat16, "float16": torch.float16, "float32": torch.float32}
    torch_dtype = dt_map[dtype_str]
    t0 = time.time()
    # fp32 for 3B (~12 GB) fits cleanly on 16 GB A4000 in inference_mode with batch=1!
    model = AutoModelForCausalLM.from_pretrained(
        model_path, dtype=torch_dtype, attn_implementation=attn_impl
    ).to("cuda:0")
    model.eval()
    all_lps, all_in = [], []
    for p_ids, t_ids, _ in seqs:
        if not t_ids:
            all_lps.append(np.array([], dtype=np.float64))
            all_in.append(np.array([], dtype=bool))
            continue
        full = torch.tensor([p_ids + t_ids], dtype=torch.long, device="cuda:0")
        out = model(input_ids=full, use_cache=False)
        plen = len(p_ids)
        logits = out.logits[0, plen - 1 : plen - 1 + len(t_ids), :]
        tok = torch.tensor(t_ids, dtype=torch.long, device="cuda:0")
        lp, ins = truncated_logprobs(logits, tok, 0.6, 20, 0.95)
        all_lps.append(lp.cpu().numpy().astype(np.float64))
        all_in.append(ins.cpu().numpy().astype(bool))
        del full, out, logits, tok, lp, ins
    dt = time.time() - t0
    del model
    gc.collect()
    torch.cuda.empty_cache()
    return all_lps, all_in, round(dt, 2)


def compare_pair(ref_lps, cand_lps, cand_in_support=None, ref_in_support=None):
    diffs = []
    diffs_first, diffs_second = [], []
    out_supp = 0
    gt_005 = 0
    tot = 0
    for idx, (r, c) in enumerate(zip(ref_lps, cand_lps)):
        r = np.asarray(r, dtype=np.float64)
        c = np.asarray(c, dtype=np.float64)
        n = len(r)
        if n == 0:
            continue
        tot += n
        ins_c = np.asarray(cand_in_support[idx], dtype=bool) if cand_in_support is not None else np.ones(n, dtype=bool)
        ins_r = np.asarray(ref_in_support[idx], dtype=bool) if ref_in_support is not None else np.ones(n, dtype=bool)
        ins = ins_c & ins_r
        out_mask = ~ins
        out_supp += int(out_mask.sum())
        ad = np.abs(c - r)
        gt_005 += int((ins & (ad > 0.05)).sum())
        diffs.append(ad[ins])
        half = n // 2
        if half > 0:
            diffs_first.append(ad[:half][ins[:half]])
            diffs_second.append(ad[half:][ins[half:]])
    d_all = np.concatenate(diffs) if diffs else np.array([0.0])
    d1 = np.concatenate(diffs_first) if diffs_first else np.array([0.0])
    d2 = np.concatenate(diffs_second) if diffs_second else np.array([0.0])
    gs = (out_supp + gt_005) / max(tot, 1)
    return {
        "total_tokens": tot,
        "outside_support": out_supp,
        "in_support_gt_0p05": gt_005,
        "gate_share_pct": round(100.0 * gs, 4),
        "pass_1pct": gs <= 0.01,
        "mean_abs_diff": round(float(d_all.mean()), 6),
        "p99_abs_diff": round(float(np.percentile(d_all, 99)), 6),
        "max_abs_diff": round(float(d_all.max()), 6),
        "first_half_mean_abs_diff": round(float(d1.mean()), 6),
        "second_half_mean_abs_diff": round(float(d2.mean()), 6),
        "second_to_first_ratio": round(float(d2.mean() / max(d1.mean(), 1e-12)), 3),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-prompts", type=int, default=16)
    ap.add_argument("--samples", type=int, default=4)
    ap.add_argument("--max-tokens", type=int, default=256)
    ap.add_argument("--gpu-util", type=float, default=0.55)
    args = ap.parse_args()

    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    os.environ["VLLM_USE_FLASHINFER_SAMPLER"] = "0"

    prompts = build_prompts(args.n_prompts)
    res = {
        "name": args.name,
        "model": args.model,
        "gpu": torch.cuda.get_device_name(0),
        "conditions": {},
    }

    configs = [
        ("bf16_default", "bfloat16", False),
        ("bf16_enforce_eager", "bfloat16", True),
        ("fp16_default", "float16", False),
    ]
    for cname, dt, eager in configs:
        print(f"[{args.name}] START {cname} (dtype={dt}, enforce_eager={eager})", flush=True)
        seqs, gen_s = sample_vllm(args.model, prompts, dt, eager, args.samples, args.max_tokens, args.gpu_util, 20261223)
        vllm_lps = [np.asarray(s[2], dtype=np.float64) for s in seqs]

        # Rescore in matching dtype (sdpa + eager), cross-dtype (sdpa + eager), and exact fp32 (eager)
        # so bf16 and fp16 engines are compared on IDENTICAL trajectories with zero sequence-set confound!
        other_dt = "float16" if dt == "bfloat16" else "bfloat16"
        pt_sdpa_lps, pt_sdpa_in, s_sdpa = score_torch(args.model, seqs, dt, "sdpa")
        pt_eager_lps, pt_eager_in, s_eager = score_torch(args.model, seqs, dt, "eager")
        other_sdpa_lps, other_sdpa_in, s_osdpa = score_torch(args.model, seqs, other_dt, "sdpa")
        other_eager_lps, other_eager_in, s_oeager = score_torch(args.model, seqs, other_dt, "eager")
        fp32_lps, fp32_in, s_fp32 = score_torch(args.model, seqs, "float32", "eager")

        res["conditions"][cname] = {
            "dtype": dt,
            "other_dtype": other_dt,
            "vllm_enforce_eager": eager,
            "gen_seconds": gen_s,
            "eval_seconds": {"sdpa": s_sdpa, "eager": s_eager, "other_sdpa": s_osdpa, "other_eager": s_oeager, "fp32": s_fp32},
            "vllm_vs_torch_sdpa": compare_pair(vllm_lps, pt_sdpa_lps, pt_sdpa_in),
            "vllm_vs_torch_eager": compare_pair(vllm_lps, pt_eager_lps, pt_eager_in),
            "torch_sdpa_vs_torch_eager": compare_pair(pt_eager_lps, pt_sdpa_lps, pt_sdpa_in, pt_eager_in),
            "vllm_vs_fp32_truth": compare_pair(fp32_lps, vllm_lps, fp32_in),
            "torch_sdpa_vs_fp32_truth": compare_pair(fp32_lps, pt_sdpa_lps, pt_sdpa_in, fp32_in),
            "torch_eager_vs_fp32_truth": compare_pair(fp32_lps, pt_eager_lps, pt_eager_in, fp32_in),
            "other_torch_sdpa_vs_other_torch_eager": compare_pair(other_eager_lps, other_sdpa_lps, other_sdpa_in, other_eager_in),
            "other_torch_sdpa_vs_fp32_truth": compare_pair(fp32_lps, other_sdpa_lps, other_sdpa_in, fp32_in),
            "other_torch_eager_vs_fp32_truth": compare_pair(fp32_lps, other_eager_lps, other_eager_in, fp32_in),
            "matched_vs_other_sdpa": compare_pair(other_sdpa_lps, pt_sdpa_lps, pt_sdpa_in, other_sdpa_in),
        }
        print(f"[{args.name}] DONE {cname}: vllm_vs_sdpa={res['conditions'][cname]['vllm_vs_torch_sdpa']['gate_share_pct']}% "
              f"vllm_vs_eager={res['conditions'][cname]['vllm_vs_torch_eager']['gate_share_pct']}% "
              f"vllm_vs_fp32={res['conditions'][cname]['vllm_vs_fp32_truth']['gate_share_pct']}% "
              f"torch_vs_fp32={res['conditions'][cname]['torch_sdpa_vs_fp32_truth']['gate_share_pct']}%", flush=True)

    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(res, indent=2) + "\n")
    print(f"[{args.name}] SAVED {out_p}", flush=True)


if __name__ == "__main__":
    main()
