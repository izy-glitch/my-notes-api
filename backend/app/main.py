# main.py
# created by Ilayda Zehra Yilmaz

from fastapi import FastAPI

from backend.app.auth import router as auth_router
from backend.app.notes import router as notes_router
app = FastAPI( title="My Notes API", version="1.0.0" )


# conventional health check: GET /healthz
@app.get("/healthz" )
def health():
    return {"ok": True }

app.include_router(auth_router)
app.include_router(notes_router)
