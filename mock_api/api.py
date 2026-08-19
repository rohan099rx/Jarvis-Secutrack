from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from mock_api.service import get_sales as service_get_sales
import tempfile
import os
import subprocess
from fastapi.responses import FileResponse


app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class SalesResponse(BaseModel):
    period: str
    total_sales: int
    total_value: float


@app.get("/")
def home():
    return {
        "message": "Mock SecuTrack API is running"
    }


@app.post("/jarvis")
def jarvis(request: ChatRequest):
    try:
        from backend.llm import run_jarvis
        response = run_jarvis(request.message)
    except Exception as e:
        # LLM backend not available; return a graceful fallback
        print("run_jarvis import/exec error:", e)
        response = "JARVIS backend not configured. (Install required AI dependencies)"

    return {
        "response": response
    }


@app.post("/jarvis/audio")
async def jarvis_audio(file: UploadFile = File(...)):

    audio_data = await file.read()

    # For now, save the upload to a temp file so Whisper can read it
    print("Received audio:", file.filename)
    print("Audio size:", len(audio_data), "bytes")

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1] or ".webm") as tmp:
            tmp.write(audio_data)
            tmp_path = tmp.name

        # Transcribe the saved audio file (lazy import so missing Whisper doesn't crash server)
        try:
            from backend.speech import transcribe_audio
            transcript = transcribe_audio(tmp_path)
        except Exception as e:
            print("transcribe_audio import/exec error:", e)
            transcript = "(transcription unavailable)"

        # Run JARVIS on the transcribed text; import lazily so server can run without AI deps
        try:
            from backend.llm import run_jarvis
            jarvis_response = run_jarvis(transcript)
        except Exception as e:
            print("run_jarvis import/exec error:", e)
            jarvis_response = "JARVIS backend not configured. (Install required AI dependencies)"

        # Try to produce server-side TTS (mp3) using macOS `say` + ffmpeg
        tts_url = None
        try:
            def generate_tts_mp3(text):
                # Create temporary AIFF then convert to MP3
                aiff = tempfile.NamedTemporaryFile(delete=False, suffix=".aiff")
                aiff_path = aiff.name
                aiff.close()

                mp3 = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
                mp3_path = mp3.name
                mp3.close()

                # Use macOS `say` to write AIFF
                try:
                    subprocess.run(["say", "-o", aiff_path, text], check=True)
                except Exception as e:
                    # say failed
                    print("TTS `say` failed:", e)
                    # cleanup
                    try:
                        os.remove(aiff_path)
                    except Exception:
                        pass
                    return None

                # Convert AIFF to MP3 with ffmpeg
                try:
                    subprocess.run(["ffmpeg", "-y", "-i", aiff_path, mp3_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                except Exception as e:
                    print("ffmpeg conversion failed:", e)
                    try:
                        os.remove(aiff_path)
                    except Exception:
                        pass
                    try:
                        os.remove(mp3_path)
                    except Exception:
                        pass
                    return None

                # remove intermediate aiff
                try:
                    os.remove(aiff_path)
                except Exception:
                    pass

                return mp3_path

            mp3_path = generate_tts_mp3(jarvis_response)
            if mp3_path:
                # expose via a simple URL path using the temp filename
                name = os.path.basename(mp3_path)
                tts_url = f"/jarvis/audio/tts/{name}"

        except Exception as e:
            print("TTS generation error:", e)

        return {
            "transcript": transcript,
            "response": jarvis_response,
            "tts_url": tts_url
        }

    finally:
        # Clean up temp file if it exists
        try:
            if 'tmp_path' in locals() and os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass




@app.get("/jarvis/audio/tts/{name}")
def serve_tts(name: str):
    # Serve a generated mp3 from the system temp directory
    path = os.path.join(tempfile.gettempdir(), name)
    # also accept files created by NamedTemporaryFile in current dir
    if not os.path.exists(path):
        # try workspace temp path
        possible = os.path.join("/tmp", name)
        if os.path.exists(possible):
            path = possible

    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="TTS audio not found")

    return FileResponse(path, media_type="audio/mpeg", filename=name)

@app.get("/sales", response_model=SalesResponse)
def get_sales(period: str = "this_month"):

    data = service_get_sales(period)

    if data is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid Sales Period"
        )

    return {
        "period": period,
        "total_sales": data["total_sales"],
        "total_value": data["total_value"]
    }


@app.get("/mock/sales/summary")
def mock_sales_summary(period: str = "this_month"):
    # lightweight wrapper around service_get_sales
    data = service_get_sales(period)

    if data is None:
        raise HTTPException(status_code=400, detail="Invalid Sales Period")

    return {
        "period": period,
        "summary": {
            "total_sales": data["total_sales"],
            "total_value": data["total_value"]
        }
    }


@app.get("/mock/analytics/business-summary")
def mock_business_summary():
    try:
        from mock_api.data import analytics_summary
        return analytics_summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/mock/users/{user_id}/profile")
def mock_user_profile(user_id: str):
    try:
        from mock_api.data import users
        user = users.get(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/mock/notes/{key}")
def mock_notes(key: str):
    try:
        from mock_api.data import mock_notes
        return {"key": key, "note": mock_notes.get(key, "")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))