# Speech-to-Text Transcription Service

## Overview

This project implements a simple yet scalable speech-to-text transcription pipeline that converts uploaded audio into text with timestamped segments. The implementation focuses on engineering decisions, maintainability, and production-readiness rather than model training.

---

## Tech Stack

- Python 3.11+
- FastAPI
- Faster-Whisper (Speech-to-Text)
- FFmpeg (Audio preprocessing)
- Uvicorn

---

## Architecture

```
                Client
                   │
            Upload Audio
                   │
            FastAPI Endpoint
                   │
          Validate File Format
                   │
        Normalize Audio (FFmpeg)
                   │
        Faster-Whisper Inference
                   │
      Generate Timestamped Transcript
                   │
            JSON Response
```

---

## Design Decisions

### 1. FastAPI

FastAPI was selected because it is lightweight, asynchronous, and provides automatic OpenAPI/Swagger documentation. It is well-suited for building high-performance REST APIs.

---

### 2. Faster-Whisper

Instead of the original Whisper implementation, Faster-Whisper was chosen because it offers:

- Faster inference
- Lower memory consumption
- CPU and GPU support
- High transcription accuracy
- Native timestamp generation

The model is loaded only once during application startup to avoid repeated initialization overhead.

---

### 3. Audio Normalization

Uploaded audio files may have different sample rates, codecs, or channel configurations. To ensure consistent transcription quality, all supported formats are converted to:

- WAV
- 16 kHz
- Mono
- PCM

using FFmpeg before inference.

Supported formats include:

- WAV
- MP3
- M4A
- FLAC
- OGG
- AAC

---

### 4. Timestamp Generation

The transcription service returns segment-level timestamps using Faster-Whisper's built-in timestamp support.

Example:

```json
{
    "start": 0.00,
    "end": 3.24,
    "text": "Hello everyone."
}
```

This output can be directly used for subtitles, indexing, search, or downstream NLP pipelines.

---

### 5. Error Handling

The service validates uploaded files before processing.

Handled scenarios include:

- Unsupported file types
- Corrupted audio
- FFmpeg conversion failures
- Model inference errors

Appropriate HTTP status codes and descriptive error messages are returned.

---

### 6. Temporary File Cleanup

Uploaded and converted files are stored only during processing and are automatically removed after transcription to minimize disk usage.

---

## Handling Different Audio Formats

All incoming audio files are normalized using FFmpeg before transcription.

This ensures:

- Consistent model input
- Improved transcription quality
- Reduced preprocessing complexity inside the model

---

## Handling Long Audio Files

For long recordings, the recommended production approach is:

1. Split audio into fixed-size chunks (30–60 seconds).
2. Transcribe each chunk independently.
3. Merge transcripts.
4. Adjust timestamps using each chunk's offset.
5. Optionally process chunks in parallel.

Benefits include:

- Lower memory usage
- Faster processing
- Better scalability
- Improved fault tolerance

---

## Production Scalability

For a production deployment, the architecture can be extended as follows:

```
                Load Balancer
                      │
              FastAPI Instances
                      │
               Message Queue
          (Redis/RabbitMQ/SQS)
                      │
        Multiple Whisper Workers
                      │
          Object Storage (S3)
                      │
         PostgreSQL / MongoDB
```

In this architecture:

- API servers remain responsive.
- Transcription runs asynchronously.
- Workers scale independently.
- Large numbers of concurrent uploads can be processed efficiently.

---

## API Design

### Upload Audio

```
POST /transcribe
```

Accepts an audio file and returns the transcript with timestamps.

Example response:

```json
{
    "status": "success",
    "language": "en",
    "duration": 24.8,
    "text": "Hello everyone.",
    "segments": [
        {
            "start": 0.0,
            "end": 2.8,
            "text": "Hello everyone."
        }
    ]
}
```

---

## Future Improvements

If this service were deployed to production, I would additionally implement:

- Background processing using Celery + Redis/RabbitMQ
- Object storage (AWS S3 / Azure Blob Storage)
- PostgreSQL or MongoDB for metadata
- JWT authentication
- Rate limiting
- Structured logging
- Monitoring with Prometheus and Grafana
- Automatic retries with exponential backoff
- Docker and Kubernetes deployment
- CI/CD pipeline using GitHub Actions

---

## Summary

This implementation demonstrates a clean, modular, and production-oriented transcription pipeline. It supports multiple audio formats, generates timestamped transcripts, handles errors gracefully, and can be scaled horizontally by separating the API layer from transcription workers. The design emphasizes simplicity, maintainability, and extensibility while following common backend engineering best practices.