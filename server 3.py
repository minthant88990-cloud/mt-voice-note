import os
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import httpx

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
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        raise HTTPException(503, "Render မှာ GROQ_API_KEY ထည့်ပါ။")
    data = await file.read(25000001)
    if not data or len(data) > 25000000:
        raise HTTPException(400, "အသံဖိုင် ဗလာဖြစ်နေပါတယ် သို့မဟုတ် 25 MB ကျော်နေပါတယ်။")
    mime = (file.content_type or "").split(";")[0].lower()
    ext = {"audio/mp4":"m4a","audio/x-m4a":"m4a","audio/webm":"webm",
           "audio/ogg":"ogg","audio/mpeg":"mp3","audio/wav":"wav"}.get(mime)
    if not ext:
        raise HTTPException(415, "အသံဖိုင်ပုံစံကို မဖတ်နိုင်ပါ။")
    try:
        async with httpx.AsyncClient(timeout=90, trust_env=False) as client:
            r = await client.post(
                "https://api.groq.com/openai/v1/audio/transcriptions",
                headers={"Authorization": "Bearer " + key},
                files={"file": ("recording." + ext, data, mime)},
                data={"model":"whisper-large-v3", "language":"my", "response_format":"json", "prompt":"မင်္ဂလာပါ။ ဒီနေ့ ပြောခဲ့တဲ့အကြောင်းတွေကို မြန်မာစာနဲ့ မှတ်ထားပါတယ်။"})
        if r.status_code in (401,403):
            raise HTTPException(502, "Groq API Key နှင့် ခွင့်ပြုချက်ကို စစ်ပါ။")
        if r.status_code == 429:
            raise HTTPException(429, "Groq အသုံးပြုခွင့် ကန့်သတ်ချက်ပြည့်နေပါတယ်။ နောက်မှ ပြန်စမ်းပါ။")
        if not r.is_success:
            raise HTTPException(502, f"Groq error {r.status_code} • အသံတိုတိုဖြင့် ပြန်စမ်းပါ။")
        text = (r.json().get("text") or "").strip()
        if not text:
            raise HTTPException(422, "အသံမကြားရပါ။ ထပ်ပြောကြည့်ပါ။")
        return {"text": text}
    except (httpx.HTTPError, ValueError, AttributeError):
        raise HTTPException(502, "Groq ဆီမှ စာသားမရပါ။ နောက်မှ ပြန်စမ်းပါ။")
