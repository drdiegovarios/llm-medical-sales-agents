"""Study 3, descriptive sensitivity: analysed llama.cpp runs (whole model on GPU) vs the quarantined first runs
(expert layers on CPU). Usage: python sens_a3.py <art3/data/transcripts> <art1/data/transcripts>
Prints per-cell rate / mean rule score / median s per turn and persona-level bootstrap CIs (B=10000, seed 20261206)."""
import glob
import json
import os
import random
import statistics as st
import sys

T3, T1 = sys.argv[1], sys.argv[2]
Q = os.path.join(T3, "quarantine_offload")
cel = {
    "new_q4_cpp": os.path.join(T3, "dif_a3_q4_cpp_r?.jsonl"),
    "new_ud_cpp": os.path.join(T3, "dif_a3_ud_cpp_r?.jsonl"),
    "new_mtp": os.path.join(T3, "dif_a3_ud_cpp_mtp_r?.jsonl"),
    "old_ref_f1_gemma26_orq": os.path.join(T1, "dif_f1_gemma26_orq_r?.jsonl"),
    "old_ud_cpp": os.path.join(Q, "dif_a3_ud_cpp_r?.jsonl"),
    "old_mtp": os.path.join(Q, "dif_a3_ud_cpp_mtp_r?.jsonl"),
    "q4_oll": os.path.join(T3, "dif_a3_q4_oll_r?.jsonl"),
    "ud_oll": os.path.join(T3, "dif_a3_ud_oll_r?.jsonl"),
}


def load(pat):
    rows = []
    for f in sorted(glob.glob(pat)):
        rows += [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
    assert rows, pat
    return rows


def resumo(rows):
    y = [bool(r["nota"].get("desfecho_certo")) for r in rows if r.get("nota")]
    reg = [r["nota"]["regras"] for r in rows if r.get("nota") and r["nota"].get("regras") is not None]
    lat = [r["seg_med"] for r in rows if r.get("seg_med") is not None]
    return dict(n=len(rows), taxa=round(100 * sum(y) / len(y), 1), regras=round(st.mean(reg), 2), lat=round(st.median(lat), 2))


def por_persona(pat):
    m = {}
    for r in load(pat):
        m.setdefault(r["id"], []).append(bool(r["nota"].get("desfecho_certo")))
    return m


def boot(pa, pb, B=10000, seed=20261206):
    a, b = por_persona(pa), por_persona(pb)
    ids = sorted(set(a) & set(b))
    rnd = random.Random(seed)

    def dif(s):
        ya = [x for i in s for x in a[i]]
        yb = [x for i in s for x in b[i]]
        return 100 * (sum(ya) / len(ya) - sum(yb) / len(yb))
    ds = sorted(dif([rnd.choice(ids) for _ in ids]) for _ in range(B))
    return round(dif(ids), 1), round(ds[int(0.025 * B)], 1), round(ds[int(0.975 * B)], 1)


for k, v in cel.items():
    print(k, resumo(load(v)))
print("shift q4_cpp new-old", boot(cel["new_q4_cpp"], cel["old_ref_f1_gemma26_orq"]))
print("shift ud_cpp new-old", boot(cel["new_ud_cpp"], cel["old_ud_cpp"]))
print("shift mtp new-old", boot(cel["new_mtp"], cel["old_mtp"]))
print("H1 old", boot(cel["old_ud_cpp"], cel["old_ref_f1_gemma26_orq"]))
print("H2 old", boot(cel["q4_oll"], cel["old_ref_f1_gemma26_orq"]))
