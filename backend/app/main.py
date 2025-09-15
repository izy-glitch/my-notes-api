# main.py
# created by Ilayda Zehra Yilmaz
from fastapi import FastAPI

app = FastAPI( title="My Notes API", version="0.1.0" )

# conventional health check
@app.get("/healthz" )
def health():
    return {"ok": True }
