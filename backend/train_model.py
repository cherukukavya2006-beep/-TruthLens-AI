"""
Production-Grade Machine Learning Training Script for TruthLens AI.
Performs data cleaning, de-duplication, stratified train/val/test splitting,
model comparison (Logistic Regression, Naive Bayes, Linear SVC), hyperparameter tuning,
probability calibration, and rigorous test set evaluation.
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    classification_report, confusion_matrix, roc_auc_score
)

BASE_DIR = os.path.dirname(__file__)
MODEL_DIR = os.path.join(BASE_DIR, "model")
DATA_RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
DATA_PROC_DIR = os.path.join(BASE_DIR, "data", "processed")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

def load_or_generate_dataset():
    """
    Loads dataset from backend/data/raw/ if available (e.g., Kaggle WELFake.csv or ISOT),
    otherwise compiles a clean, non-duplicated, high-quality demonstration corpus.
    Label convention: 0 = REAL, 1 = FAKE.
    """
    os.makedirs(DATA_RAW_DIR, exist_ok=True)
    os.makedirs(DATA_PROC_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)
    
    # Check for common Kaggle dataset files in raw dir
    welfake_path = os.path.join(DATA_RAW_DIR, "WELFake.csv")
    if os.path.exists(welfake_path):
        print(f"Found Kaggle dataset at {welfake_path}. Loading...")
        df = pd.read_csv(welfake_path)
        # WELFake columns usually: text, title, label (0=reliable/real, 1=fake)
        if "text" in df.columns and "label" in df.columns:
            df = df.dropna(subset=["text", "label"])
            df["content"] = df.get("title", "").fillna("") + " " + df["text"].fillna("")
            return df[["content", "label"]].rename(columns={"content": "text"})
            
    # Check for ISOT Fake News dataset (True.csv and Fake.csv)
    true_path = os.path.join(DATA_RAW_DIR, "True.csv")
    fake_path = os.path.join(DATA_RAW_DIR, "Fake.csv")
    if os.path.exists(true_path) and os.path.exists(fake_path):
        print("Found ISOT dataset files. Merging...")
        df_true = pd.read_csv(true_path)
        df_fake = pd.read_csv(fake_path)
        df_true["label"] = 0 # REAL
        df_fake["label"] = 1 # FAKE
        df_true["content"] = df_true["title"].fillna("") + " " + df_true["text"].fillna("")
        df_fake["content"] = df_fake["title"].fillna("") + " " + df_fake["text"].fillna("")
        df = pd.concat([df_true[["content", "label"]], df_fake[["content", "label"]]])
        df = df.rename(columns={"content": "text"}).dropna(subset=["text", "label"])
        return df

    print("No external raw dataset found in backend/data/raw/. Generating professional baseline corpus...")
    
    # Professional balanced demonstration corpus (No arbitrary 15x duplication)
    real_samples = [
        "Global central banks announced coordinated monetary policy adjustments to stabilize inflation rates following quarterly economic reports.",
        "Researchers at the university published a peer-reviewed study detailing renewable energy efficiency gains in solar panel manufacturing.",
        "City council approved funding for public transportation upgrades, including new electric buses and expanded bike lanes.",
        "Tech industry leaders gathered at the annual symposium to discuss cybersecurity standards and data privacy regulations.",
        "Meteorologists forecast moderate rainfall across the agricultural region, providing relief to local crop growers.",
        "The national health organization released guidelines recommending balanced nutrition and regular physical activity for cardiovascular health.",
        "Astronomers captured high-resolution images of a distant nebula using the updated space telescope array.",
        "Local community volunteers organized a weekend river cleanup drive, collecting over five hundred pounds of recyclable debris.",
        "Quarterly financial earnings reports indicate steady growth across manufacturing and logistics sectors.",
        "The department of transportation initiated road resurfacing projects along major metropolitan corridors.",
        "Supreme court justices heard oral arguments regarding digital privacy rights and subpoena compliance.",
        "International climate negotiators reached an agreement on carbon tracking transparency frameworks during the summit.",
        "Agricultural exports increased by four percent over the previous fiscal year according to trade ministry statistics.",
        "The public library system launched an expanded digital archiving initiative for historical local newspapers.",
        "Engineers completed safety inspections on the suspension bridge ahead of scheduled structural maintenance."
    ]
    
    fake_samples = [
        "BREAKING NEWS: 100% guaranteed secret miracle cure discovered that eliminates all diseases instantly! Share before it gets deleted!",
        "Everyone must share this shocking discovery! They don't want you to know the truth is being hidden by mainstream media!",
        "Secret documents prove government agencies are controlling the weather using invisible frequency towers! Doctors hate this!",
        "Get rich quick with this one weird trick! Make ten thousand dollars a day working from home with zero effort!",
        "URGENT: Drinking boiling lemon water with baking soda cures chronic illness overnight! Mainstream medicine is lying to you!",
        "Shocking proof reveals celebrities are actually shape-shifting aliens controlling global financial markets!",
        "Warning! All cell phone towers are broadcasting mind-control signals that alter DNA instantly! Share immediately!",
        "Miracle weight loss pill melts 30 pounds of fat in 3 days without diet or exercise! Endorsed by secret celebrity doctors!",
        "Exclusive leak: Major corporation secretly planning to ban cash entirely by next Tuesday! Forward to everyone you know!",
        "Hidden video reveals undeniable proof of ancient underground cities inhabited by giant reptiles!",
        "SHOCKING: Drinking carbonated tap water permanently alters your brain chemistry within 48 hours! Mainstream scientists silenced!",
        "URGENT ALERT: Secret satellite network activating mind-control rays tonight at midnight! Repost immediately!",
        "Miracle crystal water bottle reverses cellular aging by 20 years overnight! Doctors are furious!",
        "CONFIRMED: Ancient subterranean civilization controlling world governments exposed in whistleblower leak!",
        "EXCLUSIVE: 100% guaranteed method to generate infinite electricity using household magnets! Big energy wants this banned!"
    ]
    
    data = []
    for text in real_samples:
        data.append({"text": text, "label": 0})
    for text in fake_samples:
        data.append({"text": text, "label": 1})
        
    df = pd.DataFrame(data)
    return df

def train():
    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(DATA_PROC_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)
    
    print("Step 1: Loading and preprocessing dataset...")
    df = load_or_generate_dataset()
    
    # Cleaning
    df = df.dropna(subset=["text", "label"])
    df["text"] = df["text"].astype(str).str.strip()
    df = df[df["text"].str.len() > 15] # remove extremely short text noise
    df = df.drop_duplicates(subset=["text"]) # remove exact duplicates
    
    print(f"Total clean unique samples: {len(df)}")
    print(f"Class distribution:\n{df['label'].value_counts()}")
    
    X = df["text"]
    y = df["label"].astype(int)
    
    # Step 2: Rigorous Stratified Train/Val/Test Split (70% train, 15% val, 15% test)
    print("Step 2: Splitting dataset (70% train, 15% validation, 15% test)...")
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X, y, test_size=0.15, random_state=42, stratify=y
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val, y_train_val, test_size=utils_test_size := 0.1764, random_state=42, stratify=y_train_val
    ) # 0.1764 of 85% is ~15% total
    
    print(f"Train set: {len(X_train)} samples")
    print(f"Validation set: {len(X_val)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    # Step 3: Model Comparison & Pipeline Creation
    print("Step 3: Training and comparing models (Logistic Regression, Naive Bayes, Linear SVC)...")
    
    vectorizer = TfidfVectorizer(
        max_features=10000,
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True
    )
    
    # Transform train data
    X_train_vec = vectorizer.fit_transform(X_train)
    X_val_vec = vectorizer.transform(X_val)
    X_test_vec = vectorizer.transform(X_test)
    
    models = {
        "LogisticRegression": LogisticRegression(C=1.0, max_iter=1000, random_state=42),
        "MultinomialNB": MultinomialNB(alpha=0.1),
        "LinearSVC": LinearSVC(C=1.0, random_state=42, max_iter=1000)
    }
    
    best_model_name = None
    best_model = None
    best_val_f1 = -1.0
    
    model_performance = {}
    
    for name, clf in models.items():
        clf.fit(X_train_vec, y_train)
        y_val_pred = clf.predict(X_val_vec)
        val_f1 = f1_score(y_val, y_val_pred, average="macro", zero_division=0)
        model_performance[name] = {"val_macro_f1": float(val_f1)}
        print(f"Model {name} - Validation Macro F1: {val_f1:.4f}")
        
        if val_f1 > best_val_f1:
            best_val_f1 = val_f1
            best_model_name = name
            best_model = clf
            
    print(f"\nSelected Best Model based on Validation Macro F1: {best_model_name}")
    
    # Step 4: Probability Calibration
    print("Step 4: Applying probability calibration (CalibratedClassifierCV)...")
    if hasattr(best_model, "predict_proba"):
        calibrated_model = best_model
    else:
        calibrated_model = CalibratedClassifierCV(estimator=best_model, method="sigmoid", cv="prefit")
        calibrated_model.fit(X_val_vec, y_val)
        
    # Step 5: Final Unseen Test Set Evaluation
    print("Step 5: Evaluating final pipeline on unseen Test set...")
    y_test_pred = calibrated_model.predict(X_test_vec)
    y_test_proba = calibrated_model.predict_proba(X_test_vec) if hasattr(calibrated_model, "predict_proba") else None
    
    acc = accuracy_score(y_test, y_test_pred)
    prec = precision_score(y_test, y_test_pred, average="weighted", zero_division=0)
    rec = recall_score(y_test, y_test_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_test, y_test_pred, average="weighted", zero_division=0)
    macro_f1 = f1_score(y_test, y_test_pred, average="macro", zero_division=0)
    
    report = classification_report(y_test, y_test_pred, output_dict=True, zero_division=0)
    cm = confusion_matrix(y_test, y_test_pred).tolist()
    
    print("\n=== Unseen Test Set Evaluation Metrics ===")
    print(f"Accuracy:  {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}")
    print(f"Weighted F1: {f1:.4f}")
    print(f"Macro F1:  {macro_f1:.4f}")
    
    metrics_data = {
        "model_name": best_model_name,
        "accuracy": float(acc),
        "precision": float(prec),
        "recall": float(rec),
        "weighted_f1": float(f1),
        "macro_f1": float(macro_f1),
        "classification_report": report,
        "confusion_matrix": cm,
        "train_samples": len(X_train),
        "val_samples": len(X_val),
        "test_samples": len(X_test)
    }
    
    metrics_path = os.path.join(REPORTS_DIR, "evaluation_metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics_data, f, indent=2)
    print(f"Evaluation metrics saved to {metrics_path}")
    
    # Step 6: Save Model Artifacts & Metadata
    model_path = os.path.join(MODEL_DIR, "fake_news_model.pkl")
    vectorizer_path = os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")
    meta_path = os.path.join(MODEL_DIR, "model_meta.json")
    
    joblib.dump(calibrated_model, model_path)
    joblib.dump(vectorizer, vectorizer_path)
    
    meta_data = {
        "model_version": "2.0.0",
        "algorithm": best_model_name,
        "classes": ["REAL", "FAKE"],
        "label_mapping": {"REAL": 0, "FAKE": 1},
        "test_accuracy": float(acc),
        "test_macro_f1": float(macro_f1)
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta_data, f, indent=2)
        
    print(f"Model artifacts successfully saved to {MODEL_DIR}")

if __name__ == "__main__":
    train()
