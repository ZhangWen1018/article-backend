from fastapi import FastAPI, APIRouter, HTTPException, Depends, BackgroundTasks, Path, Query
from fastapi.responses import StreamingResponse, FileResponse
import asyncio
import os
import uuid
import tempfile
import shutil
from collections import defaultdict
from pydantic import BaseModel
import time
from scifriend.service.elf_audio import LLMChain
import aiohttp
import sys

# ----------------------------------------------------------------------------------------------------------------------
#  🧭 Live2DAPI: 将用户的输入提交给大模型，将文本输出转换成语音输出给用户
# ----------------------------------------------------------------------------------------------------------------------

API_URL = "https://api.siliconflow.cn/v1/audio/speech"
API_KEY = "sk-gnxvghzpxzjuwjdthzhfypntutplrqfpuqxurzhlslopqffo"

router = APIRouter(prefix="/elf-audio", tags=["Elf Assistant Audio"])

active_sessions = defaultdict(dict)
session_lock = asyncio.Lock()
aiohttp_session = None

class TextRequest(BaseModel):
    text: str = "你好"

# session依赖项
async def get_session_manager():
    return (active_sessions, session_lock)

async def delayed_clean(session_id: str, delay: int = 300):
    await asyncio.sleep(delay)
    async with session_lock:
        if session_id in active_sessions:
            shutil.rmtree(active_sessions[session_id]["dir"], ignore_errors=True)
            del active_sessions[session_id]

# ----------------------------------------------------------------------------------------------------------------------
#  🧭 Laudio_api_worker(): 调用语音api将切分好的文本块转换为语音
# ----------------------------------------------------------------------------------------------------------------------

async def audio_api_worker(text_queue: asyncio.Queue, audio_queue: asyncio.Queue, API_KEY):
    """异步TTS工作线程"""
    async with aiohttp.ClientSession() as session:
        while True:
            text = await text_queue.get()
            if text is None:
                await audio_queue.put(None)
                break
            print(text)

            payload = {
                "model": "FunAudioLLM/CosyVoice2-0.5B",
                "input": f"Can you say it with a happy emotion? <|endofprompt|>{text}",
                "voice": "FunAudioLLM/CosyVoice2-0.5B:diana",
                "response_format": "wav",
                "sample_rate": 44100
            }
            headers = {
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            }
            
            async with session.post(API_URL, json=payload, headers=headers) as resp:
                audio_data = await resp.read()
                await audio_queue.put(audio_data)

# ----------------------------------------------------------------------------------------------------------------------
#  🧭 /generate_audio: 前端请求地址，用户输入到语音答复的主函数
# ----------------------------------------------------------------------------------------------------------------------

@router.post("/generate_audio", summary="生成音频流")
async def generate_audio(request: TextRequest,
                        background_tasks: BackgroundTasks,
                        session_manager: tuple = Depends(get_session_manager)):
    active_sessions, session_lock = session_manager
    print("收到请求")
    llm_chain = LLMChain(API_KEY)
    session_id = str(uuid.uuid4())
    session_dir = os.path.join(tempfile.gettempdir(), f"audio_sessions/{session_id}")
    os.makedirs(session_dir, exist_ok=True)

    async with session_lock:
        active_sessions[session_id] = {
            "dir": session_dir,
            "last_access": time.time(),
            "aborted": False
        }

    async def audio_generator():
        input_text = request.text
        text_queue = asyncio.Queue()
        audio_queue = asyncio.Queue()
        
        # 启动工作协程
        llm_task = asyncio.create_task(llm_chain.stream_out(text_queue, input_text))
        worker = asyncio.create_task(audio_api_worker(text_queue, audio_queue, API_KEY))
        index = 0
        
        try:
            while True:
                async with session_lock:
                    if active_sessions[session_id].get("aborted", False):
                        llm_task.cancel()
                        worker.cancel()
                        text_queue = asyncio.Queue()
                        audio_queue = asyncio.Queue()
                        break

                audio_data = await audio_queue.get()
                if audio_data is None:
                    break

                filename = f"audio_{index}.wav"
                filepath = os.path.join(session_dir, filename)
                with open(filepath, "wb") as f:
                    f.write(audio_data)
                index += 1
                
                yield f"data: /audio/{session_id}/{filename}\n\n"
                sys.stdout.flush()
                await asyncio.sleep(0.1)
                
        finally:
            await text_queue.put(None)  # 终止信号
            await llm_task
            await worker
            background_tasks.add_task(delayed_clean, session_id)
    return StreamingResponse(
        audio_generator(),
        media_type="text/event-stream",
        headers={"X-Session-ID": session_id}
    )

# ----------------------------------------------------------------------------------------------------------------------
#  🧭 serve_audio: 提供音频文件下载地址
# ----------------------------------------------------------------------------------------------------------------------

@router.get("/audio", summary="获取音频文件")
async def serve_audio(session_id: str = Query(), filename: str = Query()):
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session_dir = active_sessions[session_id]["dir"]
    file_path = os.path.join(session_dir, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(file_path)

# ----------------------------------------------------------------------------------------------------------------------
#  🧭 clean_session: 清理会话垃圾，服务器缓存维护
# ----------------------------------------------------------------------------------------------------------------------

@router.delete("/clean-session/{session_id}", summary="清理会话")
async def clean_session(session_id: str):
    if session_id in active_sessions:
        shutil.rmtree(active_sessions[session_id]["dir"], ignore_errors=True)
        active_sessions.pop(session_id)
        return {"status": "success"}
    raise HTTPException(status_code=404, detail="Session not found")

# ----------------------------------------------------------------------------------------------------------------------
#  🧭 abort_session: 主动终止会话
# ----------------------------------------------------------------------------------------------------------------------

@router.post("/abort-session/{session_id}", summary="终止会话")
async def abort_session(session_id: str):
    async with session_lock:
        if session_id not in active_sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        active_sessions[session_id]["aborted"] = True
    return {"status": "session aborted"}