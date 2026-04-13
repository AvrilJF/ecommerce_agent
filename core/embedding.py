import os
import numpy as np
from langchain_community.embeddings import DashScopeEmbeddings
from dotenv import load_dotenv

load_dotenv()
# 通义千问Embedding，完全免费，不需要OpenAI Key
embedding = DashScopeEmbeddings(
    model="text-embedding-v2",
    dashscope_api_key=os.getenv("DASHSCOPE_API_KEY")
)

def get_embedding(text: str):
    vec = embedding.embed_query(text)
    arr = np.array(vec, dtype=np.float32)
    # 纯Python实现L2归一化，彻底告别C扩展
    norm = np.linalg.norm(arr)
    arr = arr / norm
    return arr.tolist()