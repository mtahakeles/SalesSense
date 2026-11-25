"""
Score reviews from the command line.

    python -m salessense "Kırık geldi, iade ettim"
    python -m salessense --file reviews.txt      # one review per line
"""

import argparse
import sys
from pathlib import Path

import joblib

from salessense.aspects import normalize, tag

MODEL = Path(__file__).resolve().parent.parent / "models" / "low_rating_model.joblib"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="salessense", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text", nargs="*", help="review text")
    ap.add_argument("--file", help="text file with one review per line")
    args = ap.parse_args(argv)

    reviews = [" ".join(args.text)] if args.text else []
    if args.file:
        reviews += [l.strip() for l in Path(args.file).read_text(encoding="utf-8").splitlines() if l.strip()]
    if not reviews:
        ap.error("give a review text or --file")

    if not MODEL.exists():
        sys.exit("models/low_rating_model.joblib not found - run scripts/train_model.py first")
    model = joblib.load(MODEL)
    probs = model.predict_proba([normalize(r) for r in reviews])[:, 1]

    for review, p in zip(reviews, probs):
        topics = [k for k, v in tag(review).items() if v]
        print(f"{p:6.1%}  {review[:70]}")
        print(f"        topics: {', '.join(topics) or '-'}")


if __name__ == "__main__":
    main()
