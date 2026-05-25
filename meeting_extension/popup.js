document.addEventListener('DOMContentLoaded', () => {
  const startBtn = document.getElementById('startBtn');
  const stopBtn = document.getElementById('stopBtn');
  const status = document.getElementById('status');

  // Check if already recording
  chrome.storage.local.get(['isRecording'], (result) => {
    if (result.isRecording) {
      startBtn.style.display = 'none';
      stopBtn.style.display = 'block';
      status.innerText = '🔴 Recording Meeting...';
      status.style.color = '#ef4444';
    }
  });

  startBtn.addEventListener('click', () => {
    chrome.tabs.query({active: true, currentWindow: true}, (tabs) => {
      chrome.runtime.sendMessage({ target: 'background', action: 'start', tabId: tabs[0].id });
      startBtn.style.display = 'none';
      stopBtn.style.display = 'block';
      status.innerText = '🔴 Recording Meeting...';
      status.style.color = '#ef4444';
      chrome.storage.local.set({ isRecording: true });
    });
  });

  stopBtn.addEventListener('click', () => {
    chrome.runtime.sendMessage({ target: 'background', action: 'stop' });
    startBtn.style.display = 'block';
    stopBtn.style.display = 'none';
    status.innerText = 'Uploading to AI Engine...';
    status.style.color = '#4f46e5';
    chrome.storage.local.set({ isRecording: false });
  });
});