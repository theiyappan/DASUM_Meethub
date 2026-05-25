# DASUM MeetHub

DASUM MeetHub is an AI-powered meeting summarization platform built using a microservices architecture. The system captures meeting audio, performs transcription and speaker diarization, extracts important discussion points, and generates structured abstractive summaries.

---

# System Architecture

```text
Frontend (React Dashboard)
        |
        v
Spring Boot Backend (API Gateway)
        |
        v
Message Queue / Database
        |
        v
Python AI Engine (FastAPI + ML Models)
        |
        v
Structured Meeting Summary JSON
```

---

# Tech Stack

## Frontend
- React.js
- HTML
- CSS
- JavaScript

## Backend Orchestrator
- Java 17
- Spring Boot
- Hibernate / JPA

## AI Engine
- Python 3.9+
- FastAPI
- Uvicorn
- PyTorch
- Hugging Face Transformers

## AI Models
- WhisperX
- Pyannote
- BART

## Database & Messaging
- MySQL 8+
- Kafka / RabbitMQ

## Browser Extension
- JavaScript
- Chrome Offscreen API
- MediaRecorder API

---

# Core Features

- Live browser audio capture
- Audio file upload (.wav / .webm)
- Speech transcription
- Speaker diarization
- Dialogue act classification
- Semantic filtering
- Abstractive summarization
- Structured JSON output
- Interactive dashboard UI

---

# AI Processing Pipeline

When audio enters the AI engine, it goes through the following sequence:

1. Voice Activity Detection (VAD)
2. WhisperX Transcription
3. Speaker Diarization using Pyannote
4. Timestamp and Speaker Alignment
5. Dialogue Act Classification
6. Semantic Filtering
7. Abstractive Summarization using BART
8. Structured JSON Output Generation

---

# Project Structure

```text
DASUM_Meethub/
│
├── meeting_dashboard/         # React Frontend
├── meeting_springboot/        # Spring Boot Backend
├── meeting_summarizer/        # Python AI Engine
├── meeting_extension/         # Chrome Extension
│
├── README.md
├── requirements.txt
├── pom.xml
└── package.json
```

---

# Hardware Requirements

Minimum recommended hardware:

- NVIDIA GPU with minimum 6GB VRAM
- 16GB RAM
- 20GB SSD storage

Recommended:
- RTX 3050 or better

---

# Software Requirements

Install the following before setup:

- Python 3.9+
- Java JDK 17+
- Node.js
- MySQL Server 8+
- Maven
- Git

---

# Important Note About Models

The trained DASUM model and checkpoints are NOT stored in GitHub because of their large size (~11GB).

The model must be downloaded manually.

---

# Download Custom Model

Download:

```text
final_dasum_super_model.zip
```

From:

```text
<YOUR_MODEL_DOWNLOAD_LINK>
```

Extract the folder into:

```text
DASUM_Meethub/meeting_summarizer/
```

Expected structure:

```text
meeting_summarizer/
│
├── final_dasum_super_model/
├── api_engine.py
├── requirements.txt
└── ...
```

---

# Fresh Setup Guide

## Step 1 — Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/DASUM_Meethub.git

cd DASUM_Meethub
```

---

# Step 2 — Setup Python AI Engine

Navigate to AI engine:

```bash
cd meeting_summarizer
```

Create virtual environment:

## Windows

```bash
python -m venv venv_gpu

venv_gpu\Scripts\activate
```

## Linux / Mac

```bash
python3 -m venv venv_gpu

source venv_gpu/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# Create .env File

Inside `meeting_summarizer/`, create a `.env` file:

```env
HUGGINGFACE_TOKEN=hf_your_token_here
```

This token is required for downloading Pyannote diarization weights.

Get token from:
https://huggingface.co/settings/tokens

---

# Step 3 — Setup MySQL Database

Start MySQL server.

Create database:

```sql
CREATE DATABASE meeting_summarizer_db;
```

---

# Step 4 — Setup Spring Boot Backend

Navigate to backend:

```bash
cd ../meeting_springboot
```

Update:

```text
src/main/resources/application.properties
```

Example configuration:

```properties
spring.datasource.url=jdbc:mysql://localhost:3306/meeting_summarizer_db

spring.datasource.username=root

spring.datasource.password=your_password
```

Install dependencies and run backend:

```bash
mvn clean install

mvn spring-boot:run
```

Backend runs on:

```text
http://localhost:8080
```

---

# Step 5 — Setup React Frontend

Navigate to frontend:

```bash
cd ../meeting_dashboard
```

Install dependencies:

```bash
npm install
```

Run frontend:

```bash
npm start
```

Frontend runs on:

```text
http://localhost:3000
```

or

```text
http://localhost:5173
```

depending on configuration.

---

# Step 6 — Run AI Engine

Navigate to:

```bash
cd ../meeting_summarizer
```

Activate virtual environment.

Run FastAPI server:

```bash
uvicorn api_engine:app --reload --port 8000
```

AI Engine runs on:

```text
http://localhost:8000
```

---

# Step 7 — Load Chrome Extension

1. Open Google Chrome
2. Navigate to:

```text
chrome://extensions/
```

3. Enable:
- Developer Mode

4. Click:
- Load unpacked

5. Select:

```text
meeting_extension/
```

---

# Correct Startup Order

The services must be started in this exact sequence:

1. MySQL
2. Python AI Engine
3. Spring Boot Backend
4. React Frontend
5. Chrome Extension

---

# API Communication Flow

```text
Chrome Extension / Frontend
            |
            v
Spring Boot Backend
            |
            v
Message Queue
            |
            v
FastAPI AI Engine
            |
            v
JSON Summary Response
            |
            v
MySQL + Frontend Dashboard
```

---

# Example JSON Output

```json
{
  "meeting_id": "MEET_001",
  "summary": "Project deadlines were finalized during the meeting.",
  "decisions": [
    "Backend deployment scheduled for Friday"
  ],
  "action_items": [
    {
      "assigned_to": "John",
      "task": "Deploy staging server"
    }
  ]
}
```

---

# First Run Notes

During first execution:

- WhisperX models download automatically
- Pyannote models download automatically
- Hugging Face authentication is required
- Initial startup may take several minutes

---

# Troubleshooting

## CUDA / GPU Check

Verify GPU detection:

```python
import torch

print(torch.cuda.is_available())
```

Expected output:

```text
True
```

---

## Default Ports

| Service | Port |
|----------|------|
| React Frontend | 3000 |
| FastAPI AI Engine | 8000 |
| Spring Boot Backend | 8080 |
| MySQL | 3306 |

---

## Pyannote Authentication Error

Ensure:
- Hugging Face token is valid
- Pyannote terms are accepted on Hugging Face

---

# Recommended .gitignore

```gitignore
# Python
venv/
__pycache__/
*.pyc

# Node
node_modules/

# Java
target/

# Models
final_dasum_super_model/
*.ckpt
*.bin
*.pt

# Environment
.env

# IDE
.idea/
.vscode/
```

---

# Future Improvements

- Real-time streaming summarization
- Multi-language support
- Dockerized deployment
- Kubernetes orchestration
- Redis caching
- User authentication
- Role-based access control
- WebSocket live transcription

---

# License

This project is intended for academic and research purposes.

---

# Authors

DASUM MeetHub Development Team
