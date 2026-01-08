"""
Milvus 向量数据库服务
"""
import logging
from typing import List, Dict, Any, Optional
from pymilvus import MilvusClient

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from milvus_api.settings import milvus_config
from config.model import ModelConfig

logger = logging.getLogger(__name__)


class MilvusService:
    """Milvus 向量数据库服务"""

    def __init__(self):
        """初始化 Milvus 客户端"""
        self.client = MilvusClient(
            uri=milvus_config.uri,
            db_name=milvus_config.database
        )
        self.collection_name = milvus_config.collection
        self.model_config = ModelConfig()

    def search(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        向量检索

        Args:
            query: 查询文本
            top_k: 返回结果数量
            filters: 过滤条件（如 {"book": "免疫与风湿性疾病"}）

        Returns:
            检索结果列表
        """
        try:
            # 生成查询向量
            query_vector = self.model_config.get_embedding(query)

            # 构建过滤表达式
            filter_expr = self._build_filter(filters)

            # 执行检索
            search_params = {
                "metric_type": "COSINE",
                "params": {}
            }

            results = self.client.search(
                collection_name=self.collection_name,
                data=[query_vector],
                anns_field="context_dense",
                limit=top_k,
                output_fields=["context", "book", "chapter", "chapter_name", "section", "url"],
                search_params=search_params,
                filter=filter_expr
            )

            # 格式化结果
            formatted_results = []
            for hits in results:
                for hit in hits:
                    formatted_results.append({
                        "context": hit["entity"].get("context", ""),
                        "book": hit["entity"].get("book", ""),
                        "chapter": hit["entity"].get("chapter", ""),
                        "chapter_name": hit["entity"].get("chapter_name", ""),
                        "section": hit["entity"].get("section", ""),
                        "score": hit.get("distance", 0.0),
                        "url": hit["entity"].get("url", "")
                    })

            logger.info(f"检索成功: query='{query}', results={len(formatted_results)}")
            return formatted_results

        except Exception as e:
            logger.error(f"检索失败: {e}")
            raise

    def _build_filter(self, filters: Optional[Dict[str, Any]]) -> Optional[str]:
        """
        构建 Milvus 过滤表达式

        Args:
            filters: 过滤条件字典

        Returns:
            Milvus 过滤表达式字符串
        """
        if not filters:
            return None

        conditions = []
        for key, value in filters.items():
            if isinstance(value, str):
                conditions.append(f'{key} == "{value}"')
            else:
                conditions.append(f"{key} == {value}")

        return " and ".join(conditions) if conditions else None

    def health_check(self) -> bool:
        """
        健康检查

        Returns:
            Milvus 连接是否正常
        """
        try:
            return self.client.has_collection(self.collection_name)
        except Exception as e:
            logger.error(f"健康检查失败: {e}")
            return False


# 单例实例
milvus_service = MilvusService()
