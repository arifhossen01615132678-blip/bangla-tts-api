import io
import edge_tts
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

VOICES = {
    "bd_female": "bn-BD-NabanitaNeural",
    "bd_male": "bn-BD-PradeepNeural",
    "in_female": "bn-IN-TanishaaNeural",
    "in_male": "bn-IN-BashkarNeural",
    "female": "bn-BD-NabanitaNeural",
    "male": "bn-BD-PradeepNeural",
}

@app.get("/")
def home():
    return {"status": "ok"}

@app.get("/tts")
async def tts(
    text: str = Query(..., min_length=1, max_length=1000),
    voice: str = Query("bd_male"),
    rate: str = Query("+0%"),
    pitch: str = Query("+0Hz"),
):
    selected_voice = VOICES.get(voice, VOICES["bd_male"])
    try:
        communicate = edge_tts.Communicate(
            text=text,
            voice=selected_voice,
            rate=rate,
            pitch=pitch,
        )
        audio_buffer = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])
        audio_buffer.seek(0)
        return StreamingResponse(
            audio_buffer,
            media_type="audio/mpeg",
            headers={"Content-Disposition": 'inline; filename="bangla-voice.mp3"'},
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
