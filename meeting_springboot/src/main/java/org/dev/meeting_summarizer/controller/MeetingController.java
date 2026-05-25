package org.dev.meeting_summarizer.controller;

import org.dev.meeting_summarizer.model.Meeting;
import org.dev.meeting_summarizer.repository.MeetingRepository;
import org.dev.meeting_summarizer.service.MeetingService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;

@RestController
@RequestMapping("/api/meetings")
@CrossOrigin(origins = "*") // Allows your frontend to make requests
public class MeetingController {

    @Autowired
    private MeetingService meetingService;

    @Autowired
    private MeetingRepository meetingRepository;

    @PostMapping("/upload")
    public ResponseEntity<?> uploadMeeting(@RequestParam("file") MultipartFile file) {
        try {
            Meeting savedMeeting = meetingService.processAndSaveMeeting(file);
            return ResponseEntity.ok(savedMeeting);
        } catch (Exception e) {
            return ResponseEntity.internalServerError().body("Failed to process meeting: " + e.getMessage());
        }
    }

    @GetMapping
    public ResponseEntity<List<Meeting>> getAllMeetings() {
        // We will hit this endpoint to populate the React Dashboard
        return ResponseEntity.ok(meetingRepository.findAll());
    }
}