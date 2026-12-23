#!/usr/bin/env python3
"""Exp 32: Cross-family bf16 vs fp16 colocated vLLM-vs-PyTorch truncated-support logprob mismatch audit.

For a single (model_path, dtype) cell on one GPU:
1. Generates G=4 completions across 32 deterministic VeriBench-style prompts with vLLM (T=0.6, top_p=0.95, top_k=20, max_tokens=256), recording sampled token IDs and vLLM processed logprobs.
2. Releases vLLM GPU memory and loads the exact same checkpoint in PyTorch/Transformers with the matching dtype (bfloat16 or float16).
3. Computes exact truncated-support logprobs (identical to Exp 20/24/25/26 loss_e20.truncated_logprobs: logits/T -> top_k -> top_p nucleus -> renormalize) and measures:
   - outside_support_tokens
   - abs_diff > 0.05 in-support tokens
   - gate_share = (outside + diff>0.05) / total_tokens (Exp 20/24/25/26 abort limit: 1.0%)
   - mean_abs_diff, p99_abs_diff, max_abs_diff.
"""
import argparse, gc, json, math, os, time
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
    logp_trunc = torch.log(matched_p)
    return logp_trunc, in_support


def build_prompts(n: int = 32):
    # Deterministic formal-verification / Python-to-Lean prompt stubs (zero test-split contact)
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
    prompts = []
    for i in range(n):
        name, code = base_tasks[i % len(base_tasks)]
        variant = i // len(base_tasks)
        prompts.append(
            f"Translate the following Python function `{name}_v{variant}` into Lean 4, "
            f"including executable `example` tests and formal `theorem` proofs of correctness:\n\n"
            f"```python\n{code}\n```\n\nProvide a complete Lean 4 file:\n```lean\n"
        )
    return prompts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--dtype", choices=["bfloat16", "float16"], required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-prompts", type=int, default=32)
    ap.add_argument("--samples", type=int, default=4)
    ap.add_argument("--max-tokens", type=int, default=256)
    ap.add_argument("--gpu-util", type=float, default=0.55)
    ap.add_argument("--seed", type=int, default=20261223)
    args = ap.parse_args()

    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    os.environ["VLLM_USE_FLASHINFER_SAMPLER"] = "0"

    prompts = build_prompts(args.n_prompts)
    T, TOP_P, TOP_K = 0.6, 0.95, 20

    t0 = time.time()
    from vllm import LLM, SamplingParams
    llm = LLM(
        model=args.model,
        dtype=args.dtype,
        tensor_parallel_size=1,
        gpu_memory_utilization=args.gpu_util,
        max_model_len=1024,
        seed=args.seed,
        trust_remote_code=False,
        logprobs_mode="processed_logprobs",
    )
    sp = SamplingParams(
        n=args.samples,
        temperature=T,
        top_p=TOP_P,
        top_k=TOP_K,
        max_tokens=args.max_tokens,
        logprobs=0,
        seed=args.seed,
    )
    outs = llm.generate(prompts, sp)
    samples_data = []
    for ro in outs:
        p_ids = list(ro.prompt_token_ids)
        for comp in ro.outputs:
            t_ids = list(comp.token_ids)
            if not t_ids or not comp.logprobs:
                continue
            v_lps = []
            ok = True
            for tid, lp_dict in zip(t_ids, comp.logprobs):
                if lp_dict is None or tid not in lp_dict:
                    ok = False; break
                v_lps.append(float(lp_dict[tid].logprob))
            if ok:
                samples_data.append((p_ids, t_ids, v_lps))

    # Cleanly release vLLM before loading PyTorch trainer forward pass
    del llm
    gc.collect()
    torch.cuda.empty_cache()
    t_gen = time.time() - t0

    t1 = time.time()
    from transformers import AutoModelForCausalLM
    tdtype = torch.bfloat16 if args.dtype == "bfloat16" else torch.float16
    model = AutoModelForCausalLM.from_pretrained(
        args.model, torch_dtype=tdtype, trust_remote_code=False
    ).to("cuda:0")
    model.eval()

    total_tok = 0
    outside_tok = 0
    gt05_tok = 0
    abs_diffs = []
    with torch.no_grad():
        for p_ids, t_ids, v_lps in samples_data:
            full_ids = torch.tensor([p_ids + t_ids], dtype=torch.long, device="cuda:0")
            logits = model(input_ids=full_ids).logits[0]  # (L, V)
            p_len = len(p_ids)
            gen_len = len(t_ids)
            comp_logits = logits[p_len - 1 : p_len - 1 + gen_len]
            comp_ids = torch.tensor(t_ids, dtype=torch.long, device="cuda:0")
            lp_tr, in_supp = truncated_logprobs(comp_logits, comp_ids, T, TOP_K, TOP_P)
            v_lp_t = torch.tensor(v_lps, dtype=torch.float32, device="cuda:0")
            diff = torch.abs(lp_tr - v_lp_t)

            n = gen_len
            total_tok += n
            out_n = int((~in_supp).sum().item())
            outside_tok += out_n
            in_diff = diff[in_supp]
            gt05_tok += int((in_diff > 0.05).sum().item())
            if in_diff.numel() > 0:
                abs_diffs.append(in_diff.cpu().numpy())

    all_diffs = np.concatenate(abs_diffs) if abs_diffs else np.zeros(1)
    gate_share = (outside_tok + gt05_tok) / max(total_tok, 1)
    res = {
        "name": args.name,
        "model": args.model,
        "dtype": args.dtype,
        "gpu": torch.cuda.get_device_name(0),
        "n_sequences": len(samples_data),
        "total_tokens": total_tok,
        "outside_support_tokens": outside_tok,
        "outside_support_share": outside_tok / max(total_tok, 1),
        "in_support_gt_0p05_tokens": gt05_tok,
        "gate_share": gate_share,
        "gate_share_pct": round(100.0 * gate_share, 4),
        "pass_1pct_gate": bool(gate_share <= 0.01),
        "mean_abs_diff": float(np.mean(all_diffs)),
        "p95_abs_diff": float(np.percentile(all_diffs, 95)),
        "p99_abs_diff": float(np.percentile(all_diffs, 99)),
        "max_abs_diff": float(np.max(all_diffs)),
        "gen_seconds": round(t_gen, 2),
        "eval_seconds": round(time.time() - t1, 2),
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(res, indent=2) + "\n")
    print(json.dumps(res))


if __name__ == "__main__":
    main()
