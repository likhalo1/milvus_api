"""
LLM 服务 - 用于 RAG 问答
"""
import logging
from typing import List, Dict, Any

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from config.model import ModelConfig

logger = logging.getLogger(__name__)


class LLMService:
    """LLM 服务"""

    def __init__(self):
        """初始化 LLM 服务"""
        self.model_config = ModelConfig()

    def generate_answer(
        self,
        query: str,
        contexts: List[Dict[str, Any]],
        rerank: bool = True
    ) -> str:
        """
        基于检索结果生成答案

        Args:
            query: 用户问题
            contexts: 检索到的上下文列表
            rerank: 是否重排序（暂时未启用）

        Returns:
            生成的答案
        """
        try:
            # TODO: Rerank 功能暂时未启用
            # 如果启用重排序
            # if rerank and len(contexts) > 1:
            #     contexts = self._rerank_contexts(query, contexts)

            # 构建提示词
            prompt = self._build_prompt(query, contexts)

            # 调用 LLM
            answer = self.model_config.get_llm_response(prompt)

            logger.info(f"答案生成成功: query='{query}', answer_length={len(answer)}")
            return answer

        except Exception as e:
            logger.error(f"答案生成失败: {e}")
            raise

    def _rerank_contexts(
        self,
        query: str,
        contexts: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        使用 Rerank 模型重排序上下文

        Args:
            query: 用户问题
            contexts: 检索结果列表

        Returns:
            重排序后的上下文列表
        """
        try:
            # 提取文本
            texts = [ctx["text"] for ctx in contexts]

            # 调用 DashScope Rerank API
            rerank_indexes = self.model_config.rerank(
                query=query,
                documents=texts,
                top_n=self.model_config.rerank_top_n
            )

            # 按重排序后的索引重新排列上下文
            reranked_contexts = [contexts[i] for i in rerank_indexes]

            logger.info(f"重排序成功: 从 {len(contexts)} 条结果中选出 {len(reranked_contexts)} 条")
            return reranked_contexts

        except Exception as e:
            logger.warning(f"重排序失败，返回原结果: {e}")
            return contexts[:self.model_config.rerank_top_n]

    def _build_prompt(
        self,
        query: str,
        contexts: List[Dict[str, Any]]
    ) -> str:
        """
        构建 RAG 提示词

        Args:
            query: 用户问题
            contexts: 检索结果列表

        Returns:
            完整的提示词
        """
        # 构建上下文
        context_text = ""
        for i, ctx in enumerate(contexts, 1):
            source = f"{ctx.get('book', '')} - {ctx.get('chapter_name', '')} - {ctx.get('section', '')}"
            context_text += f"\n【参考资料{i}】({source})\n{ctx['context']}\n"

        prompt = f"""你是一个专业的医学助手。请根据以下参考资料回答用户的问题。

用户问题：
{query}

{context_text}

请根据上述参考资料，用清晰、专业的语言回答用户的问题。

注意事项：
1. 答案必须基于参考资料，不要编造信息
2. 如果参考资料中没有相关信息，请明确告知
3. 保持医学专业性和准确性
4. 答案要条理清晰，便于理解

回答："""

        return prompt


# 单例实例
llm_service = LLMService()
