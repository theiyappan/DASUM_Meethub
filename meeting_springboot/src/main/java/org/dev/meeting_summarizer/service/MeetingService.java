package org.dev.meeting_summarizer.service;


import org.dev.meeting_summarizer.model.Meeting;
import org.dev.meeting_summarizer.repository.MeetingRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.reactive.function.BodyInserters;
import org.springframework.web.reactive.function.client.WebClient;

import java.util.Map;

@Service
public class MeetingService {

    @Autowired
    private MeetingRepository meetingRepository;

    // Point this to your FastAPI Python Engine
    private final WebClient webClient = WebClient.create("http://127.0.0.1:8000");

    public Meeting processAndSaveMeeting(MultipartFile file) throws Exception {
        // 1. Prepare the file to be sent to Python
        ByteArrayResource fileAsResource = new ByteArrayResource(file.getBytes()) {
            @Override
            public String getFilename() {
                return file.getOriginalFilename();
            }
        };

        MultiValueMap<String, Object> formData = new LinkedMultiValueMap<>();
        formData.add("file", fileAsResource);

        // 2. Make the HTTP POST request to the Python Engine
        Map<String, Object> pythonResponse = webClient.post()
                .uri("/process-meeting")
                .contentType(MediaType.MULTIPART_FORM_DATA)
                .body(BodyInserters.fromMultipartData(formData))
                .retrieve()
                .bodyToMono(Map.class)
                .block(); // Blocks until the AI finishes processing

        // 3. Handle potential errors from Python
        if (pythonResponse == null || "error".equals(pythonResponse.get("status"))) {
            throw new RuntimeException("Python Engine Error: " + pythonResponse.get("message"));
        }

        // 4. Map the response to our Entity and Save to MySQL
        Meeting meeting = new Meeting();
        meeting.setFilename(file.getOriginalFilename());
        meeting.setRawTranscript((String) pythonResponse.get("raw_transcript"));
        meeting.setSummary((String) pythonResponse.get("summary"));

        return meetingRepository.save(meeting);
    }
}