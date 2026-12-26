"""
Production Detector Module for TruthLens AI.
Loads the trained ML model and vectorizer, handles prediction, probability calibration,
confidence assessment, and separates ML prediction from rule-based suspicious phrase analysis.
"""

import os
import json
import joblib
import numpy as np
from suspicious_claims import detect_suspicious_phrases

MODEL_DIR = os.path.join(os.path.dirname(__file__), "model")
MODEL_PATH = os.path.join(MODEL_DIR, "fake_news_model.pkl")
VECTORIZER_PATH = os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")
META_PATH = os.path.join(MODEL_DIR, "model_meta.json")

_model = None
_vectorizer = None
_meta = None

def load_artifacts():
    global _model, _vectorizer, _meta
    if _model is not None and _vectorizer is not None:
        return _model, _vectorizer, _meta
        
    try:
        if os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH):
            _model = joblib.load(MODEL_PATH)
            _vectorizer = joblib.load(VECTORIZER_PATH)
            if os.path.exists(META_PATH):
                with open(META_PATH, "r", encoding="utf-8") as f:
                    _meta = json.load(f)
            else:
                _meta = {"model_version": "2.0.0", "algorithm": "LogisticRegression"}
            print("Production ML model and vectorizer loaded successfully.")
        else:
            print("Trained model not found. Running training script to generate production model...")
            from train_model import train
            train()
            if os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH):
                _model = joblib.load(MODEL_PATH)
                _vectorizer = joblib.load(VECTORIZER_PATH)
                if os.path.exists(META_PATH):
                    with open(META_PATH, "r", encoding="utf-8") as f:
                        _meta = json.load(f)
                else:
                    _meta = {"model_version": "2.0.0", "algorithm": "LogisticRegression"}
    except Exception as e:
        print(f"Error loading model artifacts: {e}")
        _model = None
        _vectorizer = None
        _meta = None
        
    return _model, _vectorizer, _meta

def analyze_text(text):
    """
    Analyzes input text using the trained ML model and rule-based phrase detector.
    Returns structured JSON response conforming to academic standards.
    """
    if not text or not isinstance(text, str) or len(text.strip()) == 0:
        return {
            "error": "Input text is empty or invalid."
        }, 400

    model, vectorizer, meta = load_artifacts()
    
    if model is None or vectorizer is None:
        return {
            "error": "Machine learning model is not trained or loaded. Please run setup or training script."
        }, 500

    try:
        # Preprocess and vectorization
        vec_text = vectorizer.transform([text])
        
        # Probabilities: [prob_real, prob_fake] assuming label 0=REAL, 1=FAKE
        probs = model.predict_proba(vec_text)[0]
        prob_real = float(probs[0]) * 100
        prob_fake = float(probs[1]) * 100
        
        # Determine classification
        # If probabilities are close (e.g. within 15%), mark as NEEDS VERIFICATION / UNCERTAIN
        diff = abs(prob_real - prob_fake)
        if diff < 15:
            prediction = "NEEDS VERIFICATION / UNCERTAIN"
            confidence = "Low"
        elif prob_fake > prob_real:
            prediction = "FAKE"
            confidence = "High" if prob_fake > 75 else "Medium"
        else:
            prediction = "REAL"
            confidence = "High" if prob_real > 75 else "Medium"
            
        credibility_score = int(round(prob_real))
        
        # Rule-based suspicious phrase detection (kept strictly separate from ML probability)
        suspicious_phrases = detect_suspicious_phrases(text)
        
        # Explanation generation
        if prediction == "REAL":
            explanation = "The machine learning model classifies this text as REAL based on objective linguistic patterns and standard news structure."
        elif prediction == "FAKE":
            explanation = "The machine learning model classifies this text as FAKE based on structural patterns frequently observed in unverified or misleading claims."
        else:
            explanation = "The model prediction is uncertain as the text features mixed linguistic characteristics. Further verification is recommended."
            
        if suspicious_phrases:
            explanation += f" Note: Rule-based analysis detected {len(suspicious_phrases)} potential sensational or clickbait phrase(s)."

        response_data = {
            "prediction": prediction,
            "credibility_score": credibility_score,
            "real_probability": round(prob_real, 1),
            "fake_probability": round(prob_fake, 1),
            "model_confidence": confidence,
            "confidence_level": confidence,
            "explanation": explanation,
            "suspicious_phrases": suspicious_phrases,
            "model_version": meta.get("model_version", "2.0.0") if meta else "2.0.0",
            "model_algorithm": meta.get("algorithm", "LogisticRegression") if meta else "LogisticRegression",
            "summary": text[:160] + "..." if len(text) > 160 else text,
            "disclaimer": "AI prediction is an automated machine learning assessment of text patterns and is not absolute proof of truth or falsehood."
        }
        
        return response_data, 200
        
    except Exception as e:
        return {"error": f"Prediction error: {str(e)}"}, 500
