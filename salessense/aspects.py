"""
Rule-based complaint tagger for Turkish product reviews.

Reviews are folded to lowercase ASCII first ("Değil" -> "degil"), because
a lot of people type without Turkish characters. Patterns are written in
that folded form.

The rules are deliberately simple and readable. They were built by
reading low-rated reviews and checked by hand on random samples (see
README); they will miss things and occasionally misfire.
"""

import re

_FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def normalize(text: str) -> str:
    text = text.replace("I", "ı").replace("İ", "i").lower()
    text = text.translate(_FOLD)
    # long reviews in the dataset end with the page's "Devamını Oku" (read more)
    text = re.sub(r"\s*devamini oku$", "", text)
    return re.sub(r"\s+", " ", text).strip()


ASPECTS = {
    "broken_defective": r"bozuk|bozul|defo|(?<!hayal )kirik|kiril|koptu|kopmus|kopuk|yirtik|yirtil|calismiyor|calismadi|ariza|sokuldu|patla",
    "wore_out_fast": r"karar(di|mis|ma)|soldu|solmus|paslan|tuylen|boya(si)? (atti|cikti)|kisa surede|(bir|1|iki|2) (hafta|ay)( icinde| sonra)",
    "size_fit": r"\bbeden|\bkalip|\bdar\b|\bbol\b|(kucuk|buyuk|kisa|uzun) (geldi|oldu|kaldi)|\bx?[sml]\b beden|\bxs\b|\bxl\b|\bxxl\b",
    "not_as_pictured": r"gorsel|resim(de|deki)|fotograf|alakasi yok|alakasiz|ayni degil|farkli (geldi|bir urun|renk)",
    "wrong_or_missing": r"yanlis (urun|renk|beden|gonder)|eksik|gelmedi|baska (bir )?urun",
    "used_or_fake": r"kullanilmis|acilmis|sahte|orijinal degil|orjinal degil|cakma|replika|taklit",
    "cheap_quality": r"kalitesiz|kalite(si)? (kotu|dusuk|berbat)|naylon|dandik|\bcop\b|ucuz (duruyor|gorunuyor)",
    "no_effect_or_reaction": r"etkisi(z| yok)|ise yara(madi|miyor)|fark (gormedim|yok|etmedi)|alerji|kasinti|tahris|sivilce",
    "shipping_packaging": r"kargo|teslimat|gec (geldi|teslim)|ulasmadi|kurye|paketleme|ozensiz|kutu(su)? (ezik|hasarli|yirtik|parcalanmis)",
    "return_refund": r"\biade\b|iade et|geri gonder|degisim",
}
# non-capturing groups so pandas str.contains does not warn
_COMPILED = {name: re.compile(re.sub(r"\((?!\?)", "(?:", p)) for name, p in ASPECTS.items()}


def tag(text: str) -> dict:
    """Return {aspect: 0/1} for one review."""
    t = normalize(text)
    return {name: int(bool(rx.search(t))) for name, rx in _COMPILED.items()}


def tag_series(texts):
    """Vectorised version for a pandas Series of raw review texts."""
    import pandas as pd

    folded = texts.map(normalize)
    return pd.DataFrame({name: folded.str.contains(rx).astype(int)
                         for name, rx in _COMPILED.items()})
