"""
使用 DashScope 官方 SDK 的模型配置
"""
import dashscope
from dashscope import TextEmbedding, Generation


class ModelConfig:
    """阿里云 DashScope 模型配置"""

    def __init__(self):
        # API Key 配置
        self.api_key = "sk-111905a6c0494740bc77db3407000f5a"
        dashscope.api_key = self.api_key

        # Embedding 配置
        self.embed_model = "text-embedding-v4"
        self.embed_dim = 1024  # 向量维度：64/128/256/512/768/1024/1536/2048

        # LLM 配置
        self.llm_model = "qwen-flash"

        # Rerank 配置
        self.rerank_model = "qwen3-rerank"
        self.rerank_top_n = 3

    def get_embedding(self, text):
        """
        获取文本的向量表示

        Args:
            text: 输入文本

        Returns:
            向量数组（维度为 self.embed_dim）
        """
        resp = TextEmbedding.call(
            model=self.embed_model,
            input=text,
            dimensions=self.embed_dim,
            text_type="document"
        )

        if resp.status_code == 200:
            return resp.output['embeddings'][0]['embedding']
        else:
            raise Exception(f"Embedding 调用失败: {resp.message}")

    def get_embeddings_batch(self, texts, batch_size=25):
        """
        批量获取向量

        Args:
            texts: 文本列表
            batch_size: 批次大小

        Returns:
            向量列表
        """
        all_embeddings = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            resp = TextEmbedding.call(
                model=self.embed_model,
                input=batch,
                dimensions=self.embed_dim,
                text_type="document"
            )

            if resp.status_code == 200:
                embeddings = [item['embedding'] for item in resp.output['embeddings']]
                all_embeddings.extend(embeddings)
            else:
                raise Exception(f"Embedding 批量调用失败: {resp.message}")

        return all_embeddings

    def get_llm_response(self, prompt, **kwargs):
        """
        调用 LLM 生成回复（带重试机制）

        Args:
            prompt: 提示词
            **kwargs: 其他参数（如 max_tokens, temperature 等）

        Returns:
            模型回复文本
        """
        # 默认参数
        default_params = {
            "max_tokens": 32768,
            "temperature": 0.1,
        }
        default_params.update(kwargs)

        # 重试机制
        max_retries = 3
        for attempt in range(max_retries):
            try:
                resp = Generation.call(
                    model=self.llm_model,
                    prompt=prompt,
                    **default_params
                )

                if resp.status_code == 200:
                    return resp.output.text
                else:
                    if attempt < max_retries - 1:
                        print(f"  LLM 调用失败 (状态码: {resp.status_code}), 重试 {attempt + 1}/{max_retries}...")
                        import time
                        time.sleep(2)  # 等待 2 秒后重试
                    else:
                        raise Exception(f"LLM 调用失败: {resp.message}")

            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"  LLM 调用异常: {e}, 重试 {attempt + 1}/{max_retries}...")
                    import time
                    time.sleep(2)
                else:
                    raise e

    def get_reranker(self):
        """返回 rerank 配置信息（供外部使用）"""
        return {
            "model": self.rerank_model,
            "top_n": self.rerank_top_n
        }
