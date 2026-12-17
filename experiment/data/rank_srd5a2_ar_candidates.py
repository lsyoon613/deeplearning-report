from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
inp = ROOT / "deeppurpose_mpnn_bindingdb_ic50_27025_wide_ranked.csv"
out = ROOT / "srd5a2_ar_candidates_ranked.csv"
summary_out = ROOT / "srd5a2_ar_candidate_tier_counts.csv"

df = pd.read_csv(inp)

# Broad exploratory candidate pool: both targets in the upper 40%.
df["candidate_pool_60_60"] = (
    (df["SRD5A2_percentile"] >= 60) & (df["AR_percentile"] >= 60)
)

# More stringent descriptive tiers retained for later reporting/comparison.
df["tier"] = "below_60_60"
df.loc[df["candidate_pool_60_60"], "tier"] = "candidate_60_60"
df.loc[(df["SRD5A2_percentile"] >= 70) & (df["AR_percentile"] >= 70), "tier"] = "priority_70_70"
df.loc[(df["SRD5A2_percentile"] >= 80) & (df["AR_percentile"] >= 80), "tier"] = "high_priority_80_80"

# Primary ranking score within the broad candidate pool.
df["priority_score_7_3"] = (
    0.7 * df["SRD5A2_percentile"] + 0.3 * df["AR_percentile"]
)
df["candidate_rank_60_60"] = pd.Series(pd.NA, index=df.index, dtype="Int64")
mask = df["candidate_pool_60_60"]
df.loc[mask, "candidate_rank_60_60"] = (
    df.loc[mask, "priority_score_7_3"].rank(ascending=False, method="min").astype("Int64")
)

df = df.sort_values(
    ["candidate_pool_60_60", "priority_score_7_3", "SRD5A2_percentile", "AR_percentile"],
    ascending=[False, False, False, False],
)
df.to_csv(out, index=False)

summary = (
    df.groupby("tier", sort=False)
      .size().rename("count").reset_index()
)
summary["fraction_percent"] = summary["count"] / len(df) * 100
summary.to_csv(summary_out, index=False)

print(summary.to_string(index=False))
print(f"candidate_pool_60_60={mask.sum():,}")
print(f"output={out}")
print(f"summary={summary_out}")
