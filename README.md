# SalesSense

**Why do Trendyol customers leave 1-2 star reviews, and does it depend on the category?**

The analysis uses 582,601 public Trendyol reviews of 476 products in five categories ([dataset](https://huggingface.co/datasets/Doukan/trendyol-turkish-product-reviews), CC BY-NC 4.0). Only 1.6% of the reviews are 1-2 stars, so the complaints get buried in the averages. This repo pulls them out in three ways:

1. A **rule-based tagger** for ten complaint topics in Turkish (`salessense/aspects.py`).
2. A **logistic regression** of "is this review 1-2 stars?" on those topics, with standard errors clustered by product.
3. A **TF-IDF text model** that scores how likely a review is to be negative, plus a small CLI to use it.

```
$ python -m salessense "Görseldeki gibi değil, kumaşı naylon"
 86.8%  Görseldeki gibi değil, kumaşı naylon
        topics: not_as_pictured, cheap_quality
```

## What the low reviews are about

![topics by category](visuals/topics_by_category.png)

Each category has its own main problem:

- **Clothing:** a third of the negative reviews are about size and fit.
- **Electronics:** 29% say the product arrived broken or stopped working.
- **Books:** wrong or missing items (18%) and shipping damage (13%), not the content.
- **Cosmetics:** 10% report no effect or a skin reaction, and 7% suspect a used or fake product. The fake-product rate is far higher than in any other category.
- **Accessories:** "wore out fast" (mostly jewellery darkening) shows up almost only here.

So one "improve product quality" message for every category would miss most of these. The useful actions are different in each case: better size guides for clothing, packaging and QC for electronics and books, authenticity signals for cosmetics.

## Mentioned is not the same as complained about

![odds ratios](visuals/topic_odds_ratios.png)

Some topics almost only appear when people are unhappy. A review that mentions cheap materials is about 50× more likely to be 1-2 stars, after controlling for category. **Size/fit and shipping, though, have odds ratios around 1:** people talk about them just as much in happy reviews ("beden tam oldu", "kargo hızlıydı"). Size is the #1 complaint in clothing, but counting how often "beden" appears would tell you nothing on its own. You have to look at it within the negative reviews.

## Predicting negative reviews from text

The split is by product: no product has reviews in both train and test, so the model can't memorise product names. 3-star reviews are excluded.

| model | ROC-AUC | PR-AUC | precision at 50% recall |
|---|---|---|---|
| base rate | 0.50 | 0.013 | 0.013 |
| 10 topic flags only | 0.68 | 0.14 | 0.05 |
| TF-IDF (word 1-2 + char 2-5 grams), logistic regression | **0.94** | **0.67** | **0.81** |

With only 1.3% positives in the test set, PR-AUC is the honest number. ROC-AUC looks good for almost anything on data this imbalanced. The topic tagger alone catches only part of the negatives (55% of 1-2 star reviews match any topic). Short ones like "berbat" or "hiç beğenmedim" carry no topic, and the text model picks those up.

Things I ran into:

- **Mislabeled reviews.** Some 1-star reviews are clearly positive ("bayıldım harika"), probably misclicks. With `class_weight="balanced"` each of them got a ~50× weight, and the model's top "negative" phrases turned into positive ones. Dropping the weights fixed it and raised PR-AUC.
- **Coefficients aren't explanations.** With overlapping n-grams, "güzel beğendim" got a *positive* (negative-review) weight only to offset "güzel" and "beğendim". So `results/top_phrases.csv` ranks phrases by a smoothed log-odds ratio with a z-score instead of model weights.
- **Scraper artifact.** Long reviews end with "Devamını Oku" (read more), which the model was using as a length signal. It's stripped in `normalize()`.

## Run it

```bash
pip install -r requirements.txt
python scripts/download_data.py     # ~130 MB into data/
python scripts/analyze.py           # topic tables and charts
python scripts/train_model.py       # text model -> models/low_rating_model.joblib (~1.5 min)
python -m salessense --file my_reviews.txt
```

The trained model is committed so the CLI works without retraining. If your scikit-learn version differs a lot, retrain it.

## Limits

- Topic rules are keyword based. They were checked by reading samples, not against a hand-labelled set. Labelling ~500 reviews to measure precision and recall per topic is the obvious next step.
- These are 476 popular products with many reviews. Products with few reviews or that were delisted (often the worst ones) aren't in the data.
- Star ratings are what the customer clicked, and they're sometimes wrong (see above).
