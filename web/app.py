"""
Minimal web backend for the agent orchestration system.

Wraps Orchestrator.run() in a background thread and streams progress to the
browser as newline-delimited JSON (NDJSON) — one small dependency-free
protocol, works with a plain `fetch()` + ReadableStream on the frontend, no
extra JS libraries needed.

Run locally:
    uvicorn web.app:app --reload

Deploy: see README "Deploying the web app".
"""
import json
import queue
import sys
import threading
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

# Allow imports of orchestrator/agents/tools/config from the project root,
# since this file lives in web/ rather than the root.
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from orchestrator import Orchestrator  # noqa: E402

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Agent Orchestration System")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
@app.head("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/run")
async def run_pipeline(request: Request):
    body = await request.json()
    topic = (body.get("topic") or "").strip()

    if not topic:
        def empty_stream():
            yield json.dumps({"stage": "ERROR", "output": "Please enter a topic."}) + "\n"
        return StreamingResponse(empty_stream(), media_type="application/x-ndjson")

    event_queue: "queue.Queue" = queue.Queue()

    def on_event(stage: str, output: str):
        event_queue.put({"stage": stage, "output": output})

    def worker():
        try:
            orchestrator = Orchestrator(verbose=False, on_event=on_event)
            orchestrator.run(topic)
        except Exception as e:
            event_queue.put({"stage": "ERROR", "output": str(e)})
        finally:
            event_queue.put(None)  # sentinel: stream is done

    threading.Thread(target=worker, daemon=True).start()

    def stream():
        while True:
            item = event_queue.get()
            if item is None:
                break
            yield json.dumps(item) + "\n"

    return StreamingResponse(stream(), media_type="application/x-ndjson")


@app.get("/api/health")
def health():
    return {"status": "ok"}
