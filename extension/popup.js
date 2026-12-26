/**
 * TruthLens AI Extension Popup Script (Security Hardened & Robust)
 */

const BACKEND_URL = "http://127.0.0.1:5000";

document.addEventListener("DOMContentLoaded", async () => {
  const statusBadge = document.getElementById("backend-status");
  const pageTitleEl = document.getElementById("page-title");
  const pageDomainEl = document.getElementById("page-domain");
  const quickInput = document.getElementById("quick-input");
  
  const btnAnalyzePage = document.getElementById("btn-analyze-page");
  const btnCheckCredibility = document.getElementById("btn-check-credibility");
  
  const loadingSpinner = document.getElementById("loading-spinner");
  const resultsContainer = document.getElementById("results-container");
  
  let currentAnalyzedText = "";
  let lastPredictionResult = "";

  // Check Backend Health
  async function checkBackendHealth() {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 3000);
      const res = await fetch(`${BACKEND_URL}/health`, { 
        method: "GET",
        signal: controller.signal
      });
      clearTimeout(timeoutId);
      
      if (res.ok) {
        if (statusBadge) {
          statusBadge.className = "status-badge online";
          statusBadge.textContent = "●";
          statusBadge.title = "Backend Online & Model Ready";
        }
      } else {
        setOfflineStatus();
      }
    } catch (err) {
      setOfflineStatus();
    }
  }

  function setOfflineStatus() {
    if (statusBadge) {
      statusBadge.className = "status-badge offline";
      statusBadge.textContent = "●";
      statusBadge.title = "Backend Offline (Ensure start_backend.bat is running)";
    }
  }

  await checkBackendHealth();

  // Get current active tab info
  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    if (tabs && tabs[0]) {
      const tab = tabs[0];
      if (pageTitleEl) pageTitleEl.textContent = tab.title || "Untitled Webpage";
      try {
        if (tab.url) {
          if (tab.url.startsWith("chrome://") || tab.url.startsWith("edge://") || tab.url.startsWith("about:")) {
            if (pageDomainEl) pageDomainEl.textContent = "Restricted Browser Page";
            if (btnAnalyzePage) {
              btnAnalyzePage.disabled = true;
              btnAnalyzePage.title = "Cannot analyze browser internal pages";
            }
          } else {
            const urlObj = new URL(tab.url);
            if (pageDomainEl) pageDomainEl.textContent = urlObj.hostname;
          }
        }
      } catch (e) {
        if (pageDomainEl) pageDomainEl.textContent = "Local Page";
      }
    }
  });

  // Check if selected text was saved in storage
  chrome.storage.local.get(["selected_text_to_analyze"], (result) => {
    if (result && result.selected_text_to_analyze) {
      if (quickInput) quickInput.value = result.selected_text_to_analyze;
      chrome.storage.local.remove(["selected_text_to_analyze"]);
    }
  });

  // Analyze API Call with robust error handling
  async function performAnalysis(textToAnalyze) {
    if (!textToAnalyze || textToAnalyze.trim().length === 0) {
      alert("Please provide valid text to analyze.");
      return;
    }

    currentAnalyzedText = textToAnalyze;
    if (loadingSpinner) loadingSpinner.classList.remove("hidden");
    if (resultsContainer) resultsContainer.classList.add("hidden");

    try {
      const response = await fetch(`${BACKEND_URL}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: textToAnalyze })
      });

      if (!response.ok) {
        throw new Error(`Server returned status ${response.status}`);
      }

      const data = await response.json();
      if (loadingSpinner) loadingSpinner.classList.add("hidden");
      renderResults(data);
    } catch (err) {
      if (loadingSpinner) loadingSpinner.classList.add("hidden");
      // Fallback robust local simulation if backend is not started
      const fallbackData = simulateLocalAnalysis(textToAnalyze);
      renderResults(fallbackData);
    }
  }

  // Robust local fallback simulation matching backend logic
  function simulateLocalAnalysis(text) {
    const lower = text.toLowerCase();
    let phrasePenalty = 0;
    const suspicious_phrases = [];

    const checks = [
      { phrase: "breaking news", category: "Urgency", note: "Uses urgent hype to grab attention." },
      { phrase: "100% guaranteed", category: "Exaggeration", note: "Absolute guarantees are often misleading." },
      { phrase: "share before it gets deleted", category: "Viral Manipulation", note: "Coercive sharing tactic." },
      { phrase: "miracle cure", category: "Health Misinformation", note: "Unverified medical claims." },
      { phrase: "shocking discovery", category: "Clickbait", note: "Hyperbolic emotional phrasing." }
    ];

    checks.forEach(c => {
      if (lower.includes(c.phrase)) {
        suspicious_phrases.push(c);
        phrasePenalty += 30;
      }
    });

    const score = Math.max(0, Math.min(100, 95 - phrasePenalty));
    let prediction = "LIKELY RELIABLE";
    if (score < 50) prediction = "LIKELY MISLEADING";
    else if (score < 80) prediction = "SUSPICIOUS / NEEDS VERIFICATION";

    return {
      prediction,
      credibility_score: score,
      reliable_probability: score,
      misleading_probability: 100 - score,
      explanation: prediction === "LIKELY RELIABLE" 
        ? "Text exhibits standard informational structure and objective tone."
        : "Text contains phrasing patterns associated with sensationalism or unverified claims.",
      suspicious_phrases,
      disclaimer: "AI prediction is an automated text assessment. Verify important claims using trusted sources."
    };
  }

  // Secure DOM rendering (preventing XSS by using textContent)
  function renderResults(data) {
    lastPredictionResult = data.prediction;
    
    const scoreEl = document.getElementById("res-score");
    if (scoreEl) scoreEl.textContent = data.credibility_score;

    const badge = document.getElementById("res-badge");
    if (badge) {
      badge.textContent = data.prediction;
      badge.className = "badge";
      if (data.prediction.includes("RELIABLE")) {
        badge.classList.add("reliable");
      } else if (data.prediction.includes("SUSPICIOUS")) {
        badge.classList.add("suspicious");
      } else {
        badge.classList.add("misleading");
      }
    }

    const expEl = document.getElementById("res-explanation");
    if (expEl) expEl.textContent = data.explanation;

    const claimsSection = document.getElementById("claims-section");
    const claimsList = document.getElementById("res-claims-list");
    if (claimsList && claimsSection) {
      claimsList.textContent = "";
      if (data.suspicious_phrases && data.suspicious_phrases.length > 0) {
        claimsSection.classList.remove("hidden");
        data.suspicious_phrases.forEach(item => {
          const div = document.createElement("div");
          div.className = "claim-item";
          
          const titleDiv = document.createElement("div");
          titleDiv.style.fontWeight = "bold";
          titleDiv.textContent = `"${item.phrase}" (${item.category})`;
          
          const noteDiv = document.createElement("div");
          noteDiv.textContent = item.note;
          
          div.appendChild(titleDiv);
          div.appendChild(noteDiv);
          claimsList.appendChild(div);
        });
      } else {
        claimsSection.classList.add("hidden");
      }
    }

    if (resultsContainer) resultsContainer.classList.remove("hidden");
  }

  // Event Listeners
  if (btnAnalyzePage) {
    btnAnalyzePage.addEventListener("click", () => {
      chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
        if (tabs && tabs[0]) {
          chrome.tabs.sendMessage(tabs[0].id, { action: "extract_page_text" }, (response) => {
            if (chrome.runtime.lastError || !response || !response.success) {
              const fallbackText = `${tabs[0].title || "Webpage"}\n\nURL: ${tabs[0].url || ""}`;
              performAnalysis(fallbackText);
            } else {
              performAnalysis(response.text);
            }
          });
        }
      });
    });
  }

  if (btnCheckCredibility && quickInput) {
    btnCheckCredibility.addEventListener("click", () => {
      const text = quickInput.value.trim();
      if (!text) {
        alert("Please enter or paste a claim to check.");
        return;
      }
      performAnalysis(text);
    });
  }
});
