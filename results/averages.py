"""Recalculates the average improvements from table_ii_ppa.csv.

    python results/averages.py

Zero counts are skipped, because a geometric mean can't include them.
"""
import csv
import math
from pathlib import Path

METRICS = ["cdp_mw", "lut", "ff", "delay_ns"]
data = {}
with open(Path(__file__).with_name("table_ii_ppa.csv"), newline="") as f:
    for row in csv.DictReader(f):
        if row["status"] == "passed":
            data[row["design"], row["variant"]] = [float(row[m]) for m in METRICS]


def improvement(variant, baseline):
    out = []
    for m in range(len(METRICS)):
        ratios = [math.log(v[m] / data[d, baseline][m]) for (d, name), v in data.items()
                  if name == variant and v[m] > 0 and data[d, baseline][m] > 0]
        out.append(100 * (1 - math.exp(sum(ratios) / len(ratios))))
    return out


for baseline in ("vivado_default", "vivado_optimized"):
    print(f"\nImprovement over {baseline} (%)")
    print(f"{'':18}{'Power':>8}{'LUT':>8}{'FF':>8}{'Delay':>8}")
    for variant in ("vivado_optimized", "gpt_5.6", "qwen3.8_27b"):
        if variant != baseline:
            print(f"{variant:18}" + "".join(f"{x:8.2f}" for x in improvement(variant, baseline)))
