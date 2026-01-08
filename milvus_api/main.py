"""
FastAPI 主应用
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.search import router as search_router
from settings import api_config

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("API 服务启动中...")
    logger.info(f"Milvus: {api_config.__class__.__name__}")
    yield
    # 关闭时执行
    logger.info("API 服务关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title="医学知识向量检索 API",
    description="基于 Milvus 的医学文档向量检索和 RAG 问答系统",
    version="1.0.0",
    lifespan=lifespan
)

# 添加 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(search_router)


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "医学知识向量检索 API",
        "version": "1.0.0",
        "endpoints": {
            "search": "/api/v1/search",
            "chat": "/api/v1/chat"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=api_config.host,
        port=api_config.port,
        reload=True
    )
