// This script runs on LeetCode and NeetCode

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'GET_CODE') {
    // Attempt to extract code
    let code = extractLeetCode() || extractNeetCode() || getSelectionText();
    sendResponse({ code });
  }
  return true; 
});

function extractLeetCode() {
  // Monaco editor virtualizes lines, so DOM order doesn't match visual order.
  // We must sort the elements by their CSS 'top' property.
  const lines = Array.from(document.querySelectorAll('.view-line'));
  if (lines.length > 0) {
    lines.sort((a, b) => parseInt(a.style.top || 0, 10) - parseInt(b.style.top || 0, 10));
    return lines.map(line => line.textContent).join('\n');
  }
  return null;
}

function extractNeetCode() {
  const lines = Array.from(document.querySelectorAll('.view-line'));
  if (lines.length > 0) {
    lines.sort((a, b) => parseInt(a.style.top || 0, 10) - parseInt(b.style.top || 0, 10));
    return lines.map(line => line.textContent).join('\n');
  }
  return null;
}

function getSelectionText() {
  return window.getSelection().toString();
}
