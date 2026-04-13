import json
import os
from core.db import redis_client

MAX_LEN = int(os.getenv("MAX_MEMORY_LENGTH"))

def save_memory(session_id: str, msg: dict):
    key = f"memory:{session_id}"
    memory = redis_client.get(key)
    if not memory:
        arr = []
    else:
        arr = json.loads(memory)
    
    arr.append(msg)
    if len(arr) > MAX_LEN:
        arr = arr[-MAX_LEN:]
    redis_client.set(key, json.dumps(arr, ensure_ascii=False))

def get_memory(session_id: str):
    key = f"memory:{session_id}"
    data = redis_client.get(key)
    return json.loads(data) if data else []