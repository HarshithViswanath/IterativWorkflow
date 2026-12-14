from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from graph import run

BASE = Path(__file__).parent
app = FastAPI()


class Req(BaseModel):
    topic: str


@app.post("/api/run")
def generate(req: Req):
    topic = req.topic.strip()
    if not topic:
        raise HTTPException(status_code=400, detail="Enter a topic first.")
    try:
        s = run(topic)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {e}")
    return {
        "draft": s["draft"],
        "is_approved": s["is_approved"],
        "attempt": s["attempt"],
        "history": s["history"],
    }


app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")


@app.get("/")
def index():
    return FileResponse(BASE / "static" / "index.html")