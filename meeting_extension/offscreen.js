let mediaRecorder;
let recordedChunks = [];
let audioContext; // Added global variable for the audio context

chrome.runtime.onMessage.addListener(async (message) => {
  if (message.target === 'offscreen') {
    if (message.action === 'startRecording') {
      startRecording(message.streamId);
    } else if (message.action === 'stopRecording') {
      stopRecording();
    }
  }
});

async function startRecording(streamId) {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: {
        mandatory: {
          chromeMediaSource: 'tab',
          chromeMediaSourceId: streamId
        }
      }
    });

    // ==========================================
    // THE FIX: ROUTE AUDIO BACK TO SPEAKERS
    // ==========================================
    // 1. Create the Audio Context
    audioContext = new window.AudioContext();
    // 2. Create a source node from the captured meeting stream
    const source = audioContext.createMediaStreamSource(stream);
    // 3. Connect the source directly to the computer's default speakers
    source.connect(audioContext.destination);
    // ==========================================

    mediaRecorder = new MediaRecorder(stream);
    recordedChunks = [];

    mediaRecorder.ondataavailable = (event) => {
      if (event.data.size > 0) {
        recordedChunks.push(event.data);
      }
    };

    mediaRecorder.onstop = async () => {
      const audioBlob = new Blob(recordedChunks, { type: 'audio/webm' });
      const file = new File([audioBlob], `GoogleMeet_${new Date().getTime()}.webm`, { type: 'audio/webm' });
      
      // Stop the browser's audio tracks
      stream.getTracks().forEach(track => track.stop());
      
      // ==========================================
      // CLEANUP: CLOSE THE AUDIO CONTEXT
      // ==========================================
      // This prevents memory leaks and ghost audio connections 
      // when the recording stops.
      if (audioContext && audioContext.state !== 'closed') {
          audioContext.close();
      }
      // ==========================================
      
      // Send to your Spring Boot Backend!
      await uploadToSpring(file);
      
      // Close the offscreen document to free up memory
      window.close(); 
    };

    mediaRecorder.start();
    console.log("DASum Recording started and audio routed to speakers.");

  } catch (err) {
    console.error("Failed to start recording:", err);
  }
}

function stopRecording() {
  if (mediaRecorder && mediaRecorder.state !== 'inactive') {
    mediaRecorder.stop();
  }
}

async function uploadToSpring(file) {
  const formData = new FormData();
  formData.append('file', file);

  try {
    await fetch('http://localhost:8080/api/meetings/upload', {
      method: 'POST',
      body: formData
    });
    console.log("Successfully uploaded to DASum Engine!");
  } catch (error) {
    console.error("Upload failed:", error);
  }
}