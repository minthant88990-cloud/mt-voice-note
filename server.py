import os
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from openai import OpenAI

BASE = Path(__file__).parent
app = FastAPI(title="MT Voice Note API")
app.mount("/assets", StaticFiles(directory=BASE / "public"), name="assets")

@app.get("/")
def home():
    return FileResponse(BASE / "public" / "index.html")

@app.get("/manifest.webmanifest")
def manifest():
    return FileResponse(BASE / "public" / "manifest.webmanifest", media_type="application/manifest+json")

@app.get("/sw.js")
def service_worker():
    return FileResponse(BASE / "public" / "sw.js", media_type="application/javascript")

@app.get("/icon.svg")
def icon():
    return FileResponse(BASE / "public" / "icon.svg", media_type="image/svg+xml")

@app.post("/api/transcribe")
async def transcribe(file: UploadFile = File(...)):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(503, "Server မှာ OPENAI_API_KEY မသတ်မှတ်ရသေးပါ။")
    data = await file.read()
    if not data:
        raise HTTPException(400, "အသံဖိုင် ဗလာဖြစ်နေပါတယ်။")
    if len(data) > 25 * 1024 * 1024:
        raise HTTPException(413, "အသံဖိုင်သည် 25 MB ထက်ကြီးနေပါတယ်။")
    try:
        client = OpenAI(api_key=api_key)
        result = client.audio.transcriptions.create(
            model="gpt-transcribe",
            file=(file.filename or "recording.m4a", data, file.content_type or "application/octet-stream"),
            response_format="json",
            prompt="Transcribe the speech faithfully in its original language. If the speaker uses Myanmar language, write in Myanmar Unicode script. Preserve English technical terms when spoken."
        )
        return {"text": result.text}
    except Exception as exc:
        raise HTTPException(502, f"Transcription service error: {str(exc)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
