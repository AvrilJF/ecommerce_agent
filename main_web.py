from fastapi import FastAPI, Form, File, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from agent.workflow import build_workflow
from typing import Dict, List
import os
import uuid
import asyncio
from asgiref.sync import sync_to_async

app = FastAPI()
wf = build_workflow()

# 静态文件 & 前端分离
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

sessions: Dict[str, List[dict]] = {}
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs("static", exist_ok=True)

@app.get("/", response_class=FileResponse)
def index():
    return "static/index.html"

@app.post("/upload")
async def upload_img(img: UploadFile = File(...)):
    ext = img.filename.split(".")[-1] if "." in img.filename else "jpg"
    fn = f"{uuid.uuid4()}.{ext}"
    path = os.path.join(UPLOAD_DIR, fn)
    async with asyncio.Lock():
        with open(path, "wb") as f:
            f.write(await img.read())
    return {"path": path}

@app.get("/history")
def get_history(sessionId: str):
    return {"history": sessions.get(sessionId, [])}

@app.post("/chat")
async def chat(
    sessionId: str = Form(...),
    query: str = Form(""),
    imgPath: str = Form(None)
):
    if sessionId not in sessions:
        sessions[sessionId] = []

    user_content = query if query else "【图片】"
    sessions[sessionId].append({
        "role": "user",
        "content": user_content,
        "img": imgPath
    })

    state = {
        "session_id": sessionId,
        "query": query,
        "img_path": imgPath,
        "think": "",
        "tool_result": "",
        "step": 0
    }

    final_state = await sync_to_async(wf.invoke, thread_sensitive=True)(state)
    answer = final_state["tool_result"]

    if "【图片】" in answer:
        answer = answer.replace("【图片】", "").strip()
        if not answer:
            answer = "您好，我是电商智能客服，请问有什么可以帮您？"

    sessions[sessionId].append({
        "role": "bot",
        "content": answer
    })

    return {"answer": answer}