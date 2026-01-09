"""
API 配置文件
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class MilvusConfig:
    """Milvus 配置"""

    def __init__(self):
        self.host = os.getenv("MILVUS_HOST", "127.0.0.1")
        self.port = os.getenv("MILVUS_PORT", "19530")
        self.database = os.getenv("MILVUS_DATABASE", "default")
        self.collection = os.getenv("MILVUS_COLLECTION", "ferri")
        self.uri = f"http://{self.host}:{self.port}"


class APIConfig:
    """API 配置"""

    def __init__(self):
        self.host = os.getenv("API_HOST", "0.0.0.0")
        self.port = int(os.getenv("API_PORT", "8001"))
        self.top_k_default = int(os.getenv("TOP_K_DEFAULT", "5"))
        self.rerank_top_n = int(os.getenv("RERANK_TOP_N", "3"))


# 实例化配置
milvus_config = MilvusConfig()
api_config = APIConfig()
