/**
 * TruthLens AI Content Script
 * Extracts readable text content from the current active webpage.
 */

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === "extract_page_text") {
    try {
      // Extract title and main text
      const title = document.title || "";
      const url = window.location.href || "";
      
      // Gather paragraph text and headings
      const paragraphs = Array.from(document.querySelectorAll("p, h1, h2, h3, article, section"))
        .map(el => el.innerText)
        .filter(text => text && text.trim().length > 20);
        
      let bodyText = paragraphs.join(" ");
      if (!bodyText || bodyText.length < 100) {
        bodyText = document.body ? document.body.innerText : "";
      }
      
      // Truncate if excessively long
      if (bodyText.length > 8000) {
        bodyText = bodyText.substring(0, 8000);
      }

      sendResponse({
        success: true,
        title: title,
        url: url,
        text: title + "\n\n" + bodyText
      });
    } catch (error) {
      sendResponse({
        success: false,
        error: error.message
      });
    }
  }
  return true;
});
