# -*- coding: utf-8 -*-
"""
Credi Transaction Categorizer (Hybrid: Rules + ML)
- Categories: groceries, eating_out, utilities, transport, subscriptions,
              shopping, health, entertainment, gambling, transfers_atm, other
- Pipeline: normalize -> rule_match -> ML (tfidf char+word ngrams) -> thresholding
- Fits on included demo dataset; replace with your labeled CSV to improve.
"""

import re
import unicodedata
import json
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional

import numpy as np

# sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.utils.class_weight import compute_class_weight
import joblib


# ---------------------------
# Config
# ---------------------------

CATEGORIES = [
    "groceries",
    "eating_out",
    "utilities",
    "transport",
    "subscriptions",
    "shopping",
    "health",
    "entertainment",
    "gambling",        # sensitive; be conservative
    "transfers_atm",
    "other",
]

UNCERTAIN_THRESHOLD = 0.60  # below this → "other" (or ask user)
TOPK = 3

# High-precision brand/keyword rules (EN/GR/Greeklish). Extend freely.
RULES: Dict[str, List[str]] = {
    "groceries":      [r"\balphamega\b", r"\blidl\b", r"\bcarrefour\b", r"\bsklave?nit(is|hs)?\b", r"\bsuper\s?market\b"],
    "eating_out":     [r"\bcafe\b", r"\bcoffee\b", r"\brestaurant\b", r"\bpizza\b", r"\bkebab\b", r"\bsouvlak(i|y|iaki)\b", r"\bwolt\b", r"\bfoody\b", r"\bdelivery\b"],
    "utilities":      [r"\bcyta\b", r"\bprimetel\b", r"\bepic\b", r"\belectric\b", r"\bwater\b", r"\bgas\b", r"\butilit(y|ies)\b"],
    "transport":      [r"\buber\b", r"\bbolt\b", r"\btaxi\b", r"\bpetrol\b", r"\bfuel\b", r"\bshell\b", r"\bbp\b", r"\beni\b"],
    "subscriptions":  [r"\bnetflix\b", r"\bspotify\b", r"\bapple\s?one\b", r"\bmicrosoft\s?365\b", r"\bdropbox\b", r"\bsubscription\b"],
    "shopping":       [r"\bikea\b", r"\bpublic\b", r"\bjumbo\b", r"\bzara\b", r"h&m", r"\bamazon\b", r"\bretail\b", r"\bshopping\b"],
    "health":         [r"\bpharmacy\b", r"\bapotheke\b", r"\bclinic\b", r"\bmed(ic|ical)?\b"],
    "entertainment":  [r"\bcinema\b", r"\bticket\b", r"\beventbrite\b", r"\bsteam\b", r"\bplaystation\b"],
    # Sensitive: require stronger match
    "gambling":       [r"\bopap\b", r"\bstoiximan\b", r"\bbet365\b", r"\bpokerstars\b", r"\bcasino\b"],
    "transfers_atm":  [r"\batm\b", r"\bcash\s?withdrawal\b", r"\bsepa\b", r"\bswift\b", r"\btransfer\b", r"\bp2p\b", r"\binternal\b"],
}

# ---------------------------
# Normalization & Rule Matching
# ---------------------------

def normalize(text: str) -> str:
    if text is None:
        return ""
    text = text.lower()
    # remove diacritics (Greek + others)
    text = "".join(ch for ch in unicodedata.normalize("NFD", text) if unicodedata.category(ch) != "Mn")
    # keep alnum, *, spaces
    text = re.sub(r"[^a-z0-9\s\*]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def rule_match(text: str) -> Optional[str]:
    """Return category if a high-precision rule matches."""
    t = normalize(text)
    # special: gateway extraction (helps later training)
    gw = re.search(r"\b(paypal|stripe|revolut)\s*\*?\s*([a-z0-9]+)?", t)
    if gw and gw.group(2):
        # leave to ML or user; not high precision
        pass

    # Strict order: transfers first to exclude from “spend”
    for cat in ["transfers_atm", "groceries", "eating_out", "utilities", "transport",
                "subscriptions", "shopping", "health", "entertainment", "gambling"]:
        for pat in RULES[cat]:
            if re.search(pat, t):
                # For gambling, be conservative: require exact operator + not refund/credit hint
                if cat == "gambling" and re.search(r"\brefund|chargeback|reversal\b", t):
                    continue
                return cat
    return None

# ---------------------------
# Demo Dataset (replace with your labeled CSV)
# ---------------------------

@dataclass
class TxRow:
    description: str
    category: str

DEMO: List[TxRow] = [
    TxRow("ALPHAMEGA LATSIA POS 1234", "groceries"),
    TxRow("LIDL SUPERMARKET", "groceries"),
    TxRow("WOLT DELIVERY #4523", "eating_out"),
    TxRow("COFFEE ISLAND LEDRA", "eating_out"),
    TxRow("CYTA BILL PAYMENT", "utilities"),
    TxRow("ELECTRICITY AUTH", "utilities"),
    TxRow("UBER *TRIP 839", "transport"),
    TxRow("SHELL PETROL 99", "transport"),
    TxRow("NETFLIX.COM SUBSCRIPTION", "subscriptions"),
    TxRow("SPOTIFY FAMILY", "subscriptions"),
    TxRow("AMAZON MARKETPLACE", "shopping"),
    TxRow("PUBLIC CY SHOP", "shopping"),
    TxRow("GREEN PHARMACY", "health"),
    TxRow("CITY CINEMA", "entertainment"),
    TxRow("OPAP PAYMENT", "gambling"),
    TxRow("STOIXIMAN TOPUP", "gambling"),
    TxRow("ATM WITHDRAWAL", "transfers_atm"),
    TxRow("SEPA CREDIT TRANSFER", "transfers_atm"),
    # Harder/noisy
    TxRow("PP*ALPHMEGA", "groceries"),
    TxRow("REVOLUT *PIZZAROMA", "eating_out"),
    TxRow("PRIMETEL LTD", "utilities"),
    TxRow("BP STATION LARNACA", "transport"),
    TxRow("APPLE ONE MONTHLY", "subscriptions"),
    TxRow("H&M NICOSIA MALL", "shopping"),
    TxRow("MED CLINIC VISIT", "health"),
    TxRow("TICKETMASTER ARENA", "entertainment"),
    TxRow("BET365", "gambling"),
    TxRow("INTERNAL TRANSFER", "transfers_atm"),
    TxRow("JUMBO STATIONERY", "shopping"),
    TxRow("ZARA CY", "shopping"),
    TxRow("RESTAURANT SOUVLAKI HOUSE", "eating_out"),
    TxRow("WATER BILL", "utilities"),
    TxRow("CARREFOUR MARKET", "groceries"),
    TxRow("FOODY ORDER", "eating_out"),
    # Negatives/others
    TxRow("UNKNOWN STORE 123", "other"),
    TxRow("PAYMENT RECEIVED", "other"),
]

# ---------------------------
# Model (TF-IDF + Logistic Regression)
# ---------------------------

def build_pipeline() -> Pipeline:
    # Use char n-grams to handle noisy/Greeklish strings, plus word n-grams
    vectorizer = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(3, 5),
        min_df=1,
        max_df=1.0,
        lowercase=False,  # we already normalize
        strip_accents=None
    )
    clf = LogisticRegression(
        max_iter=200,
        class_weight="balanced",
        n_jobs=None,
        C=2.0,
        solver="lbfgs",
        multi_class="auto"
    )
    return Pipeline([("tfidf", vectorizer), ("clf", clf)])


def prepare_data(rows: List[TxRow]) -> Tuple[List[str], List[str]]:
    X = [normalize(r.description) for r in rows]
    y = [r.category for r in rows]
    return X, y


def train_model(rows: List[TxRow], verbose: bool = True) -> Tuple[Pipeline, Dict[str, float]]:
    X, y = prepare_data(rows)
    # class weights just for info (pipeline uses balanced)
    classes = np.unique(y)
    cw = compute_class_weight(class_weight="balanced", classes=classes, y=y)
    class_weights = {c: float(w) for c, w in zip(classes, cw)}

    base_test_ratio = 0.25
    desired = int(np.ceil(len(X) * base_test_ratio))
    min_required = len(classes)
    test_count = max(desired, min_required)

    if test_count >= len(X):
        test_count = max(min_required, len(X) - min_required)
        if test_count <= 0:
            raise ValueError(
                "Not enough samples per class to perform stratified split. "
                "Provide more labeled data."
            )

    Xtr, Xte, ytr, yte = train_test_split(
        X,
        y,
        test_size=test_count,
        random_state=42,
        stratify=y,
    )
    pipe = build_pipeline()
    pipe.fit(Xtr, ytr)

    if verbose:
        ypred = pipe.predict(Xte)
        print("\n=== Evaluation ===")
        print(classification_report(yte, ypred, digits=3))
        print("Confusion matrix:\n", confusion_matrix(yte, ypred))
        print("\nClass weights (info):", class_weights)

    return pipe, class_weights


# ---------------------------
# Hybrid Inference
# ---------------------------

def predict_one(text: str, pipe: Pipeline, uncertain_threshold: float = UNCERTAIN_THRESHOLD
               ) -> Tuple[str, float, List[Tuple[str, float]]]:
    """Returns (category, confidence, topK list)."""
    # 1) Rule-based shortcut
    cat = rule_match(text)
    if cat:
        return cat, 0.98 if cat != "gambling" else 0.90, [(cat, 0.98)]

    # 2) ML
    x = [normalize(text)]
    probs = pipe.predict_proba(x)[0]
    labels = pipe.classes_
    order = np.argsort(probs)[::-1]
    top = [(labels[i], float(probs[i])) for i in order[:TOPK]]
    best_cat, best_p = top[0]
    if best_p < uncertain_threshold:
        return "other", best_p, top
    return best_cat, best_p, top


def predict_batch(texts: List[str], pipe: Pipeline, threshold: float = UNCERTAIN_THRESHOLD):
    out = []
    for t in texts:
        cat, conf, top = predict_one(t, pipe, threshold)
        out.append({"text": t, "category": cat, "confidence": round(conf, 3), "top": [(c, round(p, 3)) for c, p in top]})
    return out


# ---------------------------
# Save / Load
# ---------------------------

def save_model(pipe: Pipeline, path: str = "credi_tx_model.joblib"):
    joblib.dump(pipe, path)

def load_model(path: str = "credi_tx_model.joblib") -> Pipeline:
    return joblib.load(path)


# ---------------------------
# Demo run
# ---------------------------

if __name__ == "__main__":
    print("Training demo model...")
    model, class_w = train_model(DEMO, verbose=True)

    samples = [
        "ALPHAMEGA Engomi",
        "REVOLUT *PIZZAROMA",
        "CYTA MOBILE BILL",
        "BP Petrol Station",
        "NETFLIX.COM",
        "H&M MALL OF CYPRUS",
        "GREEN PHARMACY LTD",
        "CITY CINEMA NICOSIA",
        "STOIXIMAN TOPUP",
        "ATM WITHDRAWAL LEDRA",
        "UNKNOWN MERCHANT 12345"
    ]

    print("\nPredictions:")
    results = predict_batch(samples, model)
    print(json.dumps(results, indent=2, ensure_ascii=False))

    print("\nSaving model → credi_tx_model.joblib")
    save_model(model)
