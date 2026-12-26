"""
Flask Backend API for TruthLens AI.
Exposes REST endpoints for health check, text analysis, and user feedback.
"""

import os
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from detector import analyze_text, load_artifacts

app = Flask(__name__)
CORS(app)

FEEDBACK_DIR = os.path.join(os.path.dirname(__file__), "feedback")
FEEDBACK_FILE = os.path.join(FEEDBACK_DIR, "feedback.json")
REPORTS_DIR = os.path.join(os.path.dirname(__file__), "reports")
METRICS_FILE = os.path.join(REPORTS_DIR, "evaluation_metrics.json")

def save_feedback_record(record):
    os.makedirs(FEEDBACK_DIR, exist_ok=True)
    feedback_list = []
    if os.path.exists(FEEDBACK_FILE):
        try:
            with open(FEEDBACK_FILE, "r", encoding="utf-8") as f:
                feedback_list = json.load(f)
        except Exception:
            feedback_list = []
            
    feedback_list.append(record)
    with open(FEEDBACK_FILE, "w", encoding="utf-8") as f:
        json.dump(feedback_list, f, indent=2, ensure_ascii=False)

@app.route("/health", methods=["GET"])
def health_check():
    model, vectorizer, meta = load_artifacts()
    model_status = "Loaded & Ready" if model is not None else "Not Trained"
    
    test_acc = 0.0
    if os.path.exists(METRICS_FILE):
        try:
            with open(METRICS_FILE, "r", encoding="utf-8") as f:
                metrics = json.load(f)
                test_acc = metrics.get("accuracy", 0.0)
        except Exception:
            pass
            
    return jsonify({
        "status": "online",
        "service": "TruthLens AI API",
        "model_status": model_status,
        "model_version": meta.get("model_version", "2.0.0") if meta else "2.0.0",
        "algorithm": meta.get("algorithm", "LogisticRegression") if meta else "LogisticRegression",
        "test_accuracy": test_acc
    }), 200

@app.route("/analyze", methods=["POST"])
def analyze_endpoint():
    try:
        data = request.get_json()
        if not data or "text" not in data:
            return jsonify({"error": "Missing 'text' field in request body."}), 400
            
        text = data["text"]
        result, status_code = analyze_text(text)
        return jsonify(result), status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/feedback", methods=["POST"])
def feedback_endpoint():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid feedback data."}), 400
            
        record = {
            "text_snippet": data.get("text", "")[:100],
            "prediction": data.get("prediction", ""),
            "feedback_type": data.get("feedback_type", "helpful"),
            "comments": data.get("comments", ""),
            "timestamp": data.get("timestamp", "")
        }
        
        save_feedback_record(record)
        return jsonify({"success": True, "message": "Feedback received successfully. Thank you!"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("Starting TruthLens AI Flask Backend on http://127.0.0.1:5000")
    load_artifacts()
    app.run(host="127.0.0.1", port=5000, debug=True)
