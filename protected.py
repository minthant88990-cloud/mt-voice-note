import base64
import os
import secrets
from fastapi.responses import Response
from server import app


@app.middleware("http")
async def protect(request, call_next):
    if request.url.path == "/health":
        return Response("OK")
    password = os.getenv("APP_PASSWORD", "")
    if len(password) < 16:
        return Response("Set APP_PASSWORD", 503)
    expected = b"Basic " + base64.b64encode(("mt:" + password).encode())
    received = request.headers.get("authorization", "").encode()
    if not secrets.compare_digest(received, expected):
        return Response("Login required", 401, headers={
            "WWW-Authenticate": 'Basic realm="MT Voice Note"',
            "Cache-Control": "no-store",
        })
    if request.method not in ("GET", "HEAD"):
        if request.headers.get("origin") != "https://mt-voice-note.onrender.com":
            return Response("Forbidden", 403)
    response = await call_next(request)
    response.headers["Cache-Control"] = "private, no-store"
    return response
