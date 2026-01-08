"""
检索路由
"""
import logging
from fastapi import APIRouter
from pydantic import BaseModel, Field

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from milvus_api.services.milvus_svc import milvus_service
from milvus_api.services.llm_svc import llm_service
from milvus_api.settings import api_config

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1")


# 请求模型
class SearchRequest(BaseModel):
    """检索请求"""
    query: str = Field(..., description="查询文本")


class ChatRequest(BaseModel):
    """聊天请求"""
    query: str = Field(..., description="查询文本")


# 结果项模型
class ResultItem(BaseModel):
    """检索结果项"""
    query: str
    context: str
    book: str
    chapter: str
    chapter_name: str
    section: str
    score: float
    url: str


@router.post("/search")
async def search(request: SearchRequest) -> ResultItem:
    """
    向量检索接口

    根据查询文本返回最相似的文档
    """
    try:
        # 执行检索
        results = milvus_service.search(
            query=request.query,
            top_k=api_config.top_k_default
        )

        if not results:
            # 如果没有结果，返回空对象
            return ResultItem(
                query=request.query,
                context="",
                book="",
                chapter="",
                chapter_name="",
                section="",
                score=0.0,
                url=""
            )

        # 返回第一个结果
        item = results[0]
        return ResultItem(
            query=request.query,
            context=item["context"],
            book=item["book"],
            chapter=item["chapter"],
            chapter_name=item["chapter_name"],
            section=item["section"],
            score=item["score"],
            url=item["url"]
        )

    except Exception as e:
        logger.error(f"检索失败: {e}")
        return ResultItem(
            query=request.query,
            context="",
            book="",
            chapter="",
            chapter_name="",
            section="",
            score=0.0,
            url=""
        )


@router.post("/chat")
async def chat(request: ChatRequest) -> ResultItem:
    """
    RAG 问答接口

    检索 + LLM 生成答案
    """
    try:
        # 1. 检索相关文档
        contexts = milvus_service.search(
            query=request.query,
            top_k=api_config.top_k_default
        )

        if not contexts:
            return ResultItem(
                query=request.query,
                context="抱歉，没有找到相关信息。",
                book="",
                chapter="",
                chapter_name="",
                section="",
                score=0.0,
                url=""
            )

        # 2. 生成答案
        answer = llm_service.generate_answer(
            query=request.query,
            contexts=contexts,
            rerank=True
        )

        # 3. 返回答案和主要来源信息
        return ResultItem(
            query=request.query,
            context=answer,
            book=contexts[0]["book"],
            chapter=contexts[0]["chapter"],
            chapter_name=contexts[0]["chapter_name"],
            section=contexts[0]["section"],
            score=contexts[0]["score"],
            url=contexts[0]["url"]
        )

    except Exception as e:
        logger.error(f"问答失败: {e}")
        return ResultItem(
            query=request.query,
            context="",
            book="",
            chapter="",
            chapter_name="",
            section="",
            score=0.0,
            url=""
        )
