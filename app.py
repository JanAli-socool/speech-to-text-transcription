#Download the FFmpeg from this site : https://www.ffmpeg.org/download.html (For Windows User)..
# For Ubuntu Users : sudo apt update && sudo apt install ffmpeg

import os
import uuid
import shutil
import subprocess

from fastapi import FastAPI, UploadFile, File, HTTPException
from faster_whisper import WhisperModel

# -----------------------------------------------------
# Configuration
# -----------------------------------------------------

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

SUPPORTED_FORMATS = {
    ".wav",
    ".mp3",
    ".m4a",
    ".flac",
    ".ogg",
    ".aac"
}

app = FastAPI(
    title="Speech-to-Text API",
    version="1.0.0"
)

# Load model once during application startup
model = WhisperModel(
    "base",
    device="cpu",          # Change to "cuda" if GPU is available
    compute_type="int8"
)

# -----------------------------------------------------
# Audio Conversion
# -----------------------------------------------------

def normalize_audio(input_path: str, output_path: str):
    """
    Convert any supported audio format
    into 16kHz Mono WAV.
    """

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            input_path,
            "-ar",
            "16000",
            "-ac",
            "1",
            output_path,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )


# -----------------------------------------------------
# API Endpoint
# -----------------------------------------------------

@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):

    extension = os.path.splitext(file.filename)[1].lower()

    if extension not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format."
        )

    unique_name = str(uuid.uuid4())

    original_file = os.path.join(
        UPLOAD_DIR,
        unique_name + extension
    )

    wav_file = os.path.join(
        UPLOAD_DIR,
        unique_name + ".wav"
    )

    try:

        # Save uploaded file
        with open(original_file, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Convert to WAV
        normalize_audio(
            original_file,
            wav_file
        )

        # Speech-to-text
        segments, info = model.transcribe(
            wav_file,
            beam_size=5,
            word_timestamps=True
        )

        transcript = []
        full_text = ""

        for segment in segments:

            transcript.append(
                {
                    "start": round(segment.start, 2),
                    "end": round(segment.end, 2),
                    "text": segment.text.strip()
                }
            )

            full_text += segment.text.strip() + " "

        return {
            "status": "success",
            "language": info.language,
            "duration": round(info.duration, 2),
            "text": full_text.strip(),
            "segments": transcript
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:

        if os.path.exists(original_file):
            os.remove(original_file)

        if os.path.exists(wav_file):
            os.remove(wav_file)


# -----------------------------------------------------
# Health Check
# -----------------------------------------------------

@app.get("/")
def root():

    return {
        "service": "Speech-to-Text API",
        "status": "running"
    }


# -----------------------------------------------------
# Run
# -----------------------------------------------------

# uvicorn app:app --reload