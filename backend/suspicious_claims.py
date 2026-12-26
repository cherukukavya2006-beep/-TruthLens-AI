"""
Suspicious claims and phrases detection module for TruthLens AI.
Flags sensational, clickbait, and misleading phrases requiring additional verification.
"""

import re

SUSPICIOUS_PATTERNS = [
    {
        "phrase": "breaking news",
        "category": "Urgency/Clickbait",
        "weight": 0.2,
        "note": "Often used to manufacture false urgency."
    },
    {
        "phrase": "100% guaranteed",
        "category": "Exaggeration",
        "weight": 0.4,
        "note": "Absolute guarantees in complex matters are usually misleading."
    },
    {
        "phrase": "share before it gets deleted",
        "category": "Viral Manipulation",
        "weight": 0.5,
        "note": "Classic suppression myth designed to bypass critical thinking."
    },
    {
        "phrase": "they don't want you to know",
        "category": "Conspiracy Framing",
        "weight": 0.5,
        "note": "Appeal to hidden conspiracies without evidence."
    },
    {
        "phrase": "secret information",
        "category": "Conspiracy Framing",
        "weight": 0.4,
        "note": "Vague claims of hidden sources."
    },
    {
        "phrase": "miracle cure",
        "category": "Health Misinformation",
        "weight": 0.6,
        "note": "Unverified medical claims dangerous to public health."
    },
    {
        "phrase": "shocking discovery",
        "category": "Sensationalism",
        "weight": 0.3,
        "note": "Hyperbolic language designed for emotional engagement."
    },
    {
        "phrase": "everyone must share",
        "category": "Viral Manipulation",
        "weight": 0.4,
        "note": "Coercive social sharing prompt."
    },
    {
        "phrase": "confirmed by sources",
        "category": "Vague Attribution",
        "weight": 0.3,
        "note": "Anonymous or unverified sourcing."
    },
    {
        "phrase": "the truth is being hidden",
        "category": "Conspiracy Framing",
        "weight": 0.5,
        "note": "Fear-mongering assertion of censorship."
    },
    {
        "phrase": "doctors hate this",
        "category": "Clickbait Health",
        "weight": 0.5,
        "note": "Notorious clickbait formula for unverified products."
    },
    {
        "phrase": "mainstream media won't report",
        "category": "Anti-Establishment Bias",
        "weight": 0.4,
        "note": "Unsubstantiated dismissal of standard journalistic verification."
    }
]

def detect_suspicious_phrases(text):
    """
    Scans text for known suspicious phrases and returns detected items with metadata.
    """
    if not text or not isinstance(text, str):
        return []

    text_lower = text.lower()
    detected = []
    
    for item in SUSPICIOUS_PATTERNS:
        if item["phrase"] in text_lower:
            detected.append({
                "phrase": item["phrase"],
                "category": item["category"],
                "note": item["note"],
                "weight": item["weight"]
            })
            
    return detected
