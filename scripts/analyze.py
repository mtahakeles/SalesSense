"""
What do low ratings on Trendyol talk about, and how much does each topic
move the odds of a 1-2 star review?

Run from the repo root:  python scripts/analyze.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from salessense.aspects import ASPECTS, tag_series  # noqa: E402

RES, VIS = ROOT / "results", ROOT / "visuals"
RES.mkdir(exist_ok=True)
VIS.mkdir(exist_ok=True)

LABELS = {
    "broken_defective": "Broken / defective",
    "wore_out_fast": "Wore out fast",
    "size_fit": "Size / fit",
    "not_as_pictured": "Not as pictured",
    "wrong_or_missing": "Wrong / missing item",
    "used_or_fake": "Used / fake",
    "cheap_quality": "Cheap quality",
    "no_effect_or_reaction": "No effect / skin reaction",
    "shipping_packaging": "Shipping / packaging",
    "return_refund": "Return / refund",
}
CATEGORY_EN = {"Aksesuar": "Accessories", "Giyim": "Clothing", "Elektronik": "Electronics",
               "Kozmetik & Kişisel Bakım": "Cosmetics", "Kitap": "Books"}

df = pd.read_csv(ROOT / "data" / "trendyol_reviews.csv")
df["category"] = df["category"].map(CATEGORY_EN)
df["low"] = (df["point"] <= 2).astype(int)
A = tag_series(df["comment"])
aspects = list(ASPECTS)

# --- 1. overview ------------------------------------------------------------
overview = df.groupby("category").agg(
    reviews=("point", "size"), products=("product_url", "nunique"),
    mean_stars=("point", "mean"), low_share=("low", "mean"),
).sort_values("low_share", ascending=False)
print(f"{len(df):,} reviews, {df['product_url'].nunique()} products, "
      f"{df['low'].mean():.2%} are 1-2 stars\n")
print(overview.round(3), "\n")
overview.round(4).to_csv(RES / "overview_by_category.csv")

# --- 2. topic share among low reviews, by category --------------------------------
low = df["low"] == 1
share = A[low].groupby(df.loc[low, "category"]).mean().T
share["All"] = A[low].mean()
share.index = share.index.map(LABELS)
share = share.sort_values("All", ascending=False)
print("Share of 1-2 star reviews mentioning each topic\n", share.round(3), "\n")
share.round(4).to_csv(RES / "topic_share_low_reviews.csv")
coverage = (A[low].sum(axis=1) > 0).mean()
print(f"{coverage:.1%} of 1-2 star reviews match at least one topic\n")

# --- 3. logistic regression: P(low) ~ topics + category ----------------------------
# Reviews of the same product are not independent (same product, same
# seller), so standard errors are clustered by product.
X = pd.concat([A, pd.get_dummies(df["category"], drop_first=True, dtype=int)], axis=1)
X = sm.add_constant(X)
groups = pd.factorize(df["product_url"])[0]
fit = sm.GLM(df["low"], X, family=sm.families.Binomial()).fit(
    cov_type="cluster", cov_kwds={"groups": groups})

ci = fit.conf_int()
odds = pd.DataFrame({
    "odds_ratio": np.exp(fit.params[aspects]),
    "ci_low": np.exp(ci.loc[aspects, 0]),
    "ci_high": np.exp(ci.loc[aspects, 1]),
    "mentions_total": A.sum(),
    "share_of_mentions_in_low_reviews": A[low].sum() / A.sum(),
})
odds.index = odds.index.map(LABELS)
odds = odds.sort_values("odds_ratio", ascending=False)
print("Odds ratio of a 1-2 star review when the topic is mentioned\n", odds.round(2), "\n")
odds.round(3).to_csv(RES / "topic_odds_ratios.csv")

# --- charts -------------------------------------------------------------------------
plt.rcParams.update({"figure.dpi": 150, "axes.spines.top": False, "axes.spines.right": False})

cats = ["Clothing", "Accessories", "Electronics", "Cosmetics", "Books"]
fig, ax = plt.subplots(figsize=(8, 4.6))
data = share[cats].to_numpy() * 100
im = ax.imshow(data, cmap="Blues", aspect="auto", vmin=0)
ax.set_xticks(range(len(cats)), cats)
ax.set_yticks(range(len(share)), share.index)
for i in range(data.shape[0]):
    for j in range(data.shape[1]):
        ax.text(j, i, f"{data[i, j]:.0f}", ha="center", va="center",
                color="white" if data[i, j] > data.max() * 0.6 else "#333", fontsize=8)
ax.set_title("% of 1-2 star reviews mentioning each topic", loc="left", fontsize=11)
for s in ax.spines.values():
    s.set_visible(False)
fig.tight_layout()
fig.savefig(VIS / "topics_by_category.png")

fig, ax = plt.subplots(figsize=(7, 4.2))
o = odds.sort_values("odds_ratio")
ax.errorbar(o["odds_ratio"], range(len(o)),
            xerr=[o["odds_ratio"] - o["ci_low"], o["ci_high"] - o["odds_ratio"]],
            fmt="o", color="#3d5a80", capsize=3)
ax.set_yticks(range(len(o)), o.index)
ax.set_xscale("log")
ticks = [0.5, 1, 2, 5, 10, 20, 50]
ax.set_xticks(ticks, [str(t) for t in ticks])
ax.minorticks_off()
ax.axvline(1, color="grey", lw=0.8)
ax.set_xlabel("Odds ratio of a 1-2 star review (log scale, 95% CI, clustered by product)")
ax.set_title("Which topics come with low ratings", loc="left", fontsize=11)
fig.tight_layout()
fig.savefig(VIS / "topic_odds_ratios.png")
print("charts saved to visuals/")
