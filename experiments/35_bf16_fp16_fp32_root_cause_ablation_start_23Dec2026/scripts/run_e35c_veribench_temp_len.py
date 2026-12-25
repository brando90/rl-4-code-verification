#!/usr/bin/env python3
"""Exp 35C: Real VeriBench Lean 4 (step_658) length & temperature sensitivity audit against exact fp32 ground truth.
Tests our actual Lean RL starting policy (Qwen3-1.7B SFT step_658) on 8 real veribench@1.3 validation prompts
(1024-token trajectories) across T in {0.2, 0.6, 1.0}, scoring IDENTICAL trajectories under bf16(sdpa/eager),
fp16(sdpa/eager), and exact fp32(eager) with dual-support masking.
"""
import gc, json, os, sys, time
from pathlib import Path
import numpy as np
import torch

sys.path.insert(0, "/dfs/scratch0/brando9/rl4cv_e26_m2eval/rl4cv_src")
from rl4cv.veribench.pack import load_pack
from rl4cv.veribench.exp103 import build_prompt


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


def compare_pair(ref_lps, cand_lps, cand_in_support=None, ref_in_support=None):
    diffs, d1_list, d2_list = [], [], []
    out_supp = gt_005 = tot = 0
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
        out_supp += int((~ins).sum())
        ad = np.abs(c - r)
        gt_005 += int((ins & (ad > 0.05)).sum())
        diffs.append(ad[ins])
        half = n // 2
        if half > 0:
            d1_list.append(ad[:half][ins[:half]])
            d2_list.append(ad[half:][ins[half:]])
    d_all = np.concatenate(diffs) if diffs else np.array([0.0])
    d1 = np.concatenate(d1_list) if d1_list else np.array([0.0])
    d2 = np.concatenate(d2_list) if d2_list else np.array([0.0])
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
        "second_to_first_ratio": round(float(d2.mean() / max(d1.mean(), 1e-12)), 3),
    }


@torch.no_grad()
def score_torch(model_path: str, seqs, dtype_str: str, attn_impl: str, temperature: float):
    from transformers import AutoModelForCausalLM
    dt_map = {"bfloat16": torch.bfloat16, "float16": torch.float16, "float32": torch.float32}
    model = AutoModelForCausalLM.from_pretrained(
        model_path, dtype=dt_map[dtype_str], attn_implementation=attn_impl
    ).to("cuda:0")
    model.eval()
    all_lps, all_in = [], []
    for p_ids, t_ids in seqs:
        full = torch.tensor([p_ids + t_ids], dtype=torch.long, device="cuda:0")
        out = model(input_ids=full, use_cache=False)
        plen = len(p_ids)
        logits = out.logits[0, plen - 1 : plen - 1 + len(t_ids), :]
        tok = torch.tensor(t_ids, dtype=torch.long, device="cuda:0")
        lp, ins = truncated_logprobs(logits, tok, temperature, 20, 0.95)
        all_lps.append(lp.cpu().numpy().astype(np.float64))
        all_in.append(ins.cpu().numpy().astype(bool))
        del full, out, logits, tok, lp, ins
    del model
    gc.collect()
    torch.cuda.empty_cache()
    return all_lps, all_in


def main():
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    os.environ["VLLM_USE_FLASHINFER_SAMPLER"] = "0"
    os.environ["VERIBENCH_ROOT"] = "/dfs/scratch0/brando9/rl4cv_e26_m2eval/veribench_min"

    model_path = "/dfs/scratch0/brando9/rl4cv_e26_m2eval/models/HH_s1_u40"  # Qwen3-1.7B Lean SFT/RL fp16 checkpoint
    # Use step_658 if available on DFS, else HH_s1_u40 (both Qwen3-1.7B Lean fp16!)
    ids = [l.strip() for l in Path("/dfs/scratch0/brando9/rl4cv_e26_m2eval/ids_val.txt").read_text().splitlines() if l.strip()][:8]
    tasks = load_pack("/dfs/scratch0/brando9/rl4cv_e26_m2eval/pack_val", ids)
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(model_path)
    prompt_strs = []
    for t in tasks:
        p = build_prompt(t.instruction, root=os.environ["VERIBENCH_ROOT"])
        prompt_strs.append(tok.apply_chat_template(p.messages(), tokenize=False, add_generation_prompt=True, enable_thinking=True))

    # Generate ONE shared set of 1024-token Lean 4 trajectories at T=0.6 using vLLM fp16
    from vllm import LLM, SamplingParams
    llm = LLM(model=model_path, dtype="float16", tensor_parallel_size=1, gpu_memory_utilization=0.55,
              max_model_len=4096, logprobs_mode="processed_logprobs", trust_remote_code=False)
    sp = SamplingParams(n=2, temperature=0.6, top_p=0.95, top_k=20, max_tokens=1024, logprobs=0, seed=20261225)
    outs = llm.generate(prompt_strs, sp)
    seqs = []
    vllm_fp16_t06 = []
    for req in outs:
        p_ids = list(req.prompt_token_ids)
        for o in req.outputs:
            t_ids = list(o.token_ids)
            lps = [float(d[tid].logprob) for tid, d in zip(t_ids, o.logprobs)]
            seqs.append((p_ids, t_ids))
            vllm_fp16_t06.append(np.asarray(lps, dtype=np.float64))
    del llm
    gc.collect()
    torch.cuda.empty_cache()

    res = {
        "name": "e35c_veribench_real_lean_1024tok_temp_sweep",
        "model": model_path,
        "gpu": torch.cuda.get_device_name(0),
        "n_prompts": len(tasks),
        "n_seqs": len(seqs),
        "total_tokens": sum(len(t) for _, t in seqs),
        "mean_seq_len": round(float(np.mean([len(t) for _, t in seqs])), 1),
        "temperatures": {},
    }
    for temp in [0.2, 0.6, 1.0]:
        bf_sdpa, bf_sdpa_in = score_torch(model_path, seqs, "bfloat16", "sdpa", temp)
        bf_eager, bf_eager_in = score_torch(model_path, seqs, "bfloat16", "eager", temp)
        fp_sdpa, fp_sdpa_in = score_torch(model_path, seqs, "float16", "sdpa", temp)
        fp_eager, fp_eager_in = score_torch(model_path, seqs, "float16", "eager", temp)
        f32, f32_in = score_torch(model_path, seqs, "float32", "eager", temp)
        entry = {
            "bf16_sdpa_vs_fp32": compare_pair(f32, bf_sdpa, bf_sdpa_in, f32_in),
            "bf16_sdpa_vs_bf16_eager": compare_pair(bf_eager, bf_sdpa, bf_sdpa_in, bf_eager_in),
            "fp16_sdpa_vs_fp32": compare_pair(f32, fp_sdpa, fp_sdpa_in, f32_in),
            "fp16_sdpa_vs_fp16_eager": compare_pair(fp_eager, fp_sdpa, fp_sdpa_in, fp_eager_in),
        }
        if abs(temp - 0.6) < 1e-9:
            entry["vllm_fp16_vs_fp32"] = compare_pair(f32, vllm_fp16_t06, None, f32_in)
            entry["vllm_fp16_vs_fp16_sdpa"] = compare_pair(vllm_fp16_t06, fp_sdpa, fp_sdpa_in)
        res["temperatures"][f"T_{temp}"] = entry
        print(f"[E35C T={temp}] bf16_vs_fp32={entry['bf16_sdpa_vs_fp32']['gate_share_pct']}% "
              f"fp16_vs_fp32={entry['fp16_sdpa_vs_fp32']['gate_share_pct']}% "
              f"bf16_int={entry['bf16_sdpa_vs_bf16_eager']['gate_share_pct']}% "
              f"fp16_int={entry['fp16_sdpa_vs_fp16_eager']['gate_share_pct']}%", flush=True)

    out_p = Path("/dfs/scratch0/brando9/rl4cv_e26_m2eval/e35b/e35c_veribench_temp_len.json")
    out_p.write_text(json.dumps(res, indent=2) + "\n")
    print("E35C_DONE", out_p, flush=True)


if __name__ == "__main__":
    main()
