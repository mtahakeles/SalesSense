"""Download the Trendyol reviews dataset (CC BY-NC 4.0) into data/."""

from pathlib import Path

import requests

URL = ("https://huggingface.co/datasets/Doukan/trendyol-turkish-product-reviews/"
       "resolve/main/trendyol_reviews_20251212_000835.csv")
OUT = Path(__file__).resolve().parent.parent / "data" / "trendyol_reviews.csv"

if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    with requests.get(URL, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(OUT, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    print(f"saved {OUT} ({OUT.stat().st_size / 1e6:.0f} MB)")
