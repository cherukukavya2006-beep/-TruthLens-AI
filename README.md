# TruthLens AI – Fake News Detection Browser Extension

**"Check before you trust."**

TruthLens AI is an academic EDP major project designed to help users analyze online news, social media posts, articles, text-based emails, and web content to identify potentially misleading or suspicious information in real time.

---

## 🚀 Problem Statement & Objective

With the rapid dissemination of unverified information across digital media platforms, users frequently encounter clickbait, sensationalized claims, and fabricated articles. 

**Objective:**
Develop a lightweight, high-performance Chrome browser extension backed by a local Python Flask API and a Scikit-learn machine learning model (TF-IDF + Logistic Regression) that provides instant credibility assessment, suspicious phrase detection, and transparent verification explanations without compromising user privacy.

---

## 🛠️ Technology Stack

- **Extension:** HTML5, CSS3, Vanilla JavaScript, Chrome Extensions Manifest V3, Chrome Storage API, Content Scripts
- **Backend:** Python 3, Flask, Flask-CORS
- **Machine Learning:** Scikit-learn, TF-IDF Vectorizer, Logistic Regression, Pandas, NumPy
- **Design:** Dark navy UI (#0f172a), clean slate cards, blue and purple accents, responsive layout

---

## 🏗️ System Architecture & Workflow

```mermaid
graph TD
    A[Webpage / Selected Text / Quick Input] -->|Chrome Extension Popup| B(Chrome Extension Script)
    B -->|HTTP POST /analyze| C(Flask REST API)
    C -->|TF-IDF Vectorizer| D[Feature Extraction]
    D -->|Logistic Regression Model| E[Probability & Credibility Score]
    C -->|Rule-Based Scanner| F[Suspicious Claim Detection]
    E --> G[Structured JSON Response]
    F --> G
    G -->|Render Results| H[Extension UI Popup]
```

---

## 📂 Project Structure

```text
TruthLens-AI/
├── extension/
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.css
│   ├── popup.js
│   ├── background.js
│   ├── content.js
│   └── icons/
│       ├── icon16.png
│       ├── icon48.png
│       └── icon128.png
├── backend/
│   ├── app.py
│   ├── detector.py
│   ├── train_model.py
│   ├── suspicious_claims.py
│   ├── requirements.txt
│   ├── model/
│   │   ├── fake_news_model.pkl
│   │   └── tfidf_vectorizer.pkl
│   ├── data/
│   │   └── dataset.csv
│   └── feedback/
│       └── feedback.json
├── demo/
│   └── demo_news.txt
├── setup.bat
├── start_backend.bat
└── README.md
```

---

## 📥 Installation & Execution Instructions (Windows)

### Step 1: Run Automatic Setup
Double-click `setup.bat` (or run it from command prompt):
- Automatically checks Python 3 availability.
- Creates a Python virtual environment (`backend/venv`).
- Installs all dependencies from `backend/requirements.txt`.
- Trains the TF-IDF + Logistic Regression model and saves artifacts.

### Step 2: Start the Flask Backend
Double-click `start_backend.bat`:
- Activates the virtual environment.
- Launches the Flask API server at `http://127.0.0.1:5000`.

### Step 3: Install the Chrome Extension
1. Open Google Chrome and navigate to `chrome://extensions/`.
2. Enable **Developer mode** using the toggle switch in the top-right corner.
3. Click **Load unpacked** in the top-left corner.
4. Select the `extension` folder from this project directory.
5. The TruthLens AI icon will appear in your Chrome toolbar.

---

## 🔌 API Endpoints

- `GET /health`
  - Returns API status and model readiness.
- `POST /analyze`
  - Accepts JSON: `{"text": "news article or claim"}`
  - Returns credibility score, classification, probabilities, explanation, and suspicious phrases.
- `POST /feedback`
  - Accepts user feedback (helpful / not helpful / incorrect) and stores it locally.

---

## 🔒 Privacy & Security

- **On-Demand Analysis:** Analyzes page content strictly when the user initiates an action.
- **No Browsing History Collection:** Does not monitor or track browsing activity.
- **Local Processing:** Runs locally via Flask and Scikit-learn without transmitting personal data to external servers.

---

## 📜 Disclaimer

*AI prediction is not proof of truth or falsehood. Verify important claims using trusted professional news sources and official fact-checking registries.*
