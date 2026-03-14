import os
import uuid
import tempfile
import pathlib
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from bonga.tts import TTS, TTSConfig
from bonga.stt import STT, STTConfig

app = FastAPI(title="Bonga Web API")

# Serve static files for the frontend
app.mount("/static", StaticFiles(directory="static"), name="static")

ROOT = pathlib.Path(__file__).resolve().parent
OUT_DIR = ROOT / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Reusable singletons to prevent loading models multiple times
_tts = None
_stt = None

def get_tts():
    global _tts
    if _tts is None:
        use_cuda = os.getenv("BONGA_DEVICE", "cpu").lower() == "cuda"
        try:
            _tts = TTS(TTSConfig(use_cuda=use_cuda))
        except Exception as e:
            print(f"Error loading TTS: {e}")
            raise HTTPException(status_code=500, detail="Failed to initialize TTS model")
    return _tts

def get_stt():
    global _stt
    if _stt is None:
        try:
            _stt = STT(STTConfig())
        except Exception as e:
            print(f"Error loading STT: {e}")
            raise HTTPException(status_code=500, detail="Failed to initialize STT model")
    return _stt

@app.post("/api/tts")
async def api_tts(text: str = Form(...)):
    if not text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
        
    tts = get_tts()
    out_wav = OUT_DIR / f"tts_{uuid.uuid4().hex}.wav"
    
    try:
        tts.synthesize_to_wav(text, str(out_wav))
        return FileResponse(path=out_wav, media_type="audio/wav", filename="tts.wav")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Synthesis failed: {e}")

@app.post("/api/stt")
async def api_stt(audio: UploadFile = File(...)):
    if not audio.filename:
        raise HTTPException(status_code=400, detail="No audio file provided")
        
    stt = get_stt()
    
    # Save the uploaded file to a temporary location
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            content = await audio.read()
            tmp.write(content)
            audio_path = tmp.name
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read upload: {e}")
    
    # Process the audio file
    try:
        text = stt.transcribe(audio_path)
    except Exception as e:
        if os.path.exists(audio_path):
            os.remove(audio_path)
        raise HTTPException(status_code=500, detail=f"Transcription failed: {e}")
    
    # Cleanup and return
    if os.path.exists(audio_path):
        os.remove(audio_path)
        
    return JSONResponse(content={"text": text})

@app.get("/")
def read_index():
    return FileResponse("static/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)