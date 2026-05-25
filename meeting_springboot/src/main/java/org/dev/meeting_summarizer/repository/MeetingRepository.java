package org.dev.meeting_summarizer.repository;

import org.dev.meeting_summarizer.model.Meeting;
import org.springframework.data.jpa.repository.JpaRepository;

public interface MeetingRepository extends JpaRepository<Meeting, Long> {
}