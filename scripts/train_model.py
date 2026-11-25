"""
Predict whether a review is 1-2 stars from its text.

Two models, both logistic regression:
  - topics only: the 10 rule-based topic flags (interpretable baseline)
  - text: TF-IDF on word 1-2 grams + character 2-5 grams of the folded text

The train/test split is by product, so a product's reviews are never in both
sets (otherwise the model can memorise product-specific words).
3-star reviews are left out: they are mixed and would blur the target.

Run from the repo root:  python scripts/train_model.py
"""

import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import FeatureUnion, make_pipeline

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from salessense.aspects import normalize, tag_series  # noqa: E402

df = pd.read_csv(ROOT / "data" / "trendyol_reviews.csv")
df = df[df["point"] != 3].reset_index(drop=True)
y = (df["point"] <= 2).astype(int).to_numpy()
text = df["comment"].map(normalize)

split = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=0)
tr, te = next(split.split(df, y, groups=df["product_url"]))
print(f"train {len(tr):,} / test {len(te):,} reviews, "
      f"low share {y[tr].mean():.2%} / {y[te].mean():.2%}")

results = {}

# --- topics only --------------------------------------------------------------------
A = tag_series(df["comment"]).to_numpy()
topic_lr = LogisticRegression(max_iter=1000, class_weight="balanced").fit(A[tr], y[tr])
p_topic = topic_lr.predict_proba(A[te])[:, 1]

# --- TF-IDF -------------------------------------------------------------------------
features = FeatureUnion([
    ("word", TfidfVectorizer(ngram_range=(1, 2), min_df=20, max_features=60_000,
                             sublinear_tf=True)),
    ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=10,
                             max_features=60_000, sublinear_tf=True)),
])
# No class weights here: they multiply the pull of the few mislabeled
# reviews (positive text, 1 star) and the rankings we care about (ROC/PR-AUC)
# don't need them.
text_model = make_pipeline(features, LogisticRegression(C=1, max_iter=2000))
text_model.fit(text.iloc[tr], y[tr])
p_text = text_model.predict_proba(text.iloc[te])[:, 1]


def report(name, p):
    prec, rec, _ = precision_recall_curve(y[te], p)
    at_50 = prec[np.argmin(np.abs(rec - 0.5))]
    results[name] = {
        "roc_auc": roc_auc_score(y[te], p),
        "pr_auc": average_precision_score(y[te], p),
        "precision_at_50pct_recall": at_50,
    }


report("Base rate", np.full(len(te), y[tr].mean()))
report("Topics only (10 flags)", p_topic)
report("TF-IDF text model", p_text)
res = pd.DataFrame(results).T.round(3)
print("\n", res, "\n")
res.to_csv(ROOT / "results" / "model_comparison.csv")

# Which phrases separate low from high reviews? Not the model coefficients:
# with overlapping n-grams they offset each other (e.g. "guzel begendim"
# gets a positive weight only to cancel "guzel" and "begendim"). Instead,
# a smoothed log-odds ratio per phrase with its z-score, on training data.
cv = CountVectorizer(ngram_range=(1, 2), min_df=100, binary=True)
C = cv.fit_transform(text.iloc[tr])
low_counts = np.asarray(C[y[tr] == 1].sum(axis=0)).ravel() + 0.5
high_counts = np.asarray(C[y[tr] == 0].sum(axis=0)).ravel() + 0.5
n_low, n_high = (y[tr] == 1).sum(), (y[tr] == 0).sum()
log_or = (np.log(low_counts / (n_low - low_counts))
          - np.log(high_counts / (n_high - high_counts)))
se = np.sqrt(1 / low_counts + 1 / (n_low - low_counts)
             + 1 / high_counts + 1 / (n_high - high_counts))
phr = pd.DataFrame({"phrase": cv.get_feature_names_out(), "log_odds_ratio": log_or,
                    "z": log_or / se, "reviews": np.asarray(C.sum(axis=0)).ravel()})
top_low = phr.sort_values("z", ascending=False).head(25)
top_high = phr.sort_values("z").head(25)
print("most 'low-rating' phrases\n", top_low.head(15).round(2).to_string(index=False))
pd.concat([top_low.assign(side="low"), top_high.assign(side="high")]).round(3).to_csv(
    ROOT / "results" / "top_phrases.csv", index=False)

# the saved model is what `python -m salessense` uses
(ROOT / "models").mkdir(exist_ok=True)
joblib.dump(text_model, ROOT / "models" / "low_rating_model.joblib", compress=3)
print("saved models/low_rating_model.joblib")
