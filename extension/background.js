/**
 * TruthLens AI Background Service Worker
 * Handles context menu actions and extension events.
 */

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "truthlens-analyze-selection",
    title: "Analyze Selected Text with TruthLens AI",
    contexts: ["selection"]
  });
});

chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (info.menuItemId === "truthlens-analyze-selection" && info.selectionText) {
    // Store selected text in local storage so popup can pick it up
    chrome.storage.local.set({
      selected_text_to_analyze: info.selectionText
    }, () => {
      // Open popup or notify user
      console.log("TruthLens: Selected text stored for analysis.");
    });
  }
});
