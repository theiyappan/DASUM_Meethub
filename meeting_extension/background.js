async function setupOffscreenDocument(path) {
  const existingContexts = await chrome.runtime.getContexts({});
  const offscreenDocument = existingContexts.find((c) => c.contextType === 'OFFSCREEN_DOCUMENT');
  if (!offscreenDocument) {
    await chrome.offscreen.createDocument({
      url: path,
      reasons: ['USER_MEDIA'],
      justification: 'Recording meeting audio',
    });
  }
}

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.target === 'background') {
    if (message.action === 'start') {
      setupOffscreenDocument('offscreen.html').then(() => {
        // Capture the audio from the current tab
        chrome.tabCapture.getMediaStreamId({ targetTabId: message.tabId }, (streamId) => {
          chrome.runtime.sendMessage({
            target: 'offscreen',
            action: 'startRecording',
            streamId: streamId
          });
        });
      });
    } else if (message.action === 'stop') {
      chrome.runtime.sendMessage({ target: 'offscreen', action: 'stopRecording' });
    }
  }
});