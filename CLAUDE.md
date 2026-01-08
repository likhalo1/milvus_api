# CLAUDE.md

这个文件为 Claude Code (claude.ai/code) 提供项目指导。

## 项目概述

这是一个基于 Python 的**医学知识向量检索 API 系统**。

医学文档（Markdown）已经完成向量化处理并存储到 Milvus 向量数据库中。API 提供向量检索和 RAG 问答服务。

## 项目结构

```
neo4j/
├── config/
│   └── model.py              # 模型配置中心（DashScope API）
│
├── milvus_api/               # API 接口代码目录
│   ├── main.py               # FastAPI 主应用入口
│   ├── settings.py           # API 配置文件
│   ├── routes/               # 路由模块
│   │   └── search.py         # 检索和问答路由
│   └── services/             # 业务逻辑层
│       ├── milvus_svc.py    # Milvus 向量检索服务
│       └── llm_svc.py       # LLM 生成服务
│
├── milvus_api_test/          # API 测试代码目录
│   ├── test_search.py       # 测试向量检索
│   ├── test_chat.py         # 测试 RAG 问答
│   ├── test_batch.py        # 批量测试
│   └── test_context_field.py # 测试 context 字段
│
├── scripts/                  # 数据处理脚本（已完成，不用管）
│
└── data/
    ├── input/                # 原始 Markdown 文件
    └── json_with_vectors/    # 已导入 Milvus 的带向量 JSON
```

## 核心配置

### 模型配置 (config/model.py)

使用**阿里云 DashScope API**：

| 功能 | 模型 | 说明 |
|------|------|------|
| LLM | `qwen-flash` | 文本生成、问答 |
| Embedding | `text-embedding-v4` | **1024** 维向量 |
| Rerank | `qwen3-rerank` | 重排序，top_n=3 |

**重要参数**：
- 向量维度：**1024**
- 批量处理大小：**25**

### Milvus 配置

```python
MILVUS_CONFIG = {
    "host": "127.0.0.1",
    "port": "19530",
    "database": "default",
    "collection": "ferri"
}
```

### Milvus Collection Schema

```python
{
    "id": INT64,              # 主键
    "context": VARCHAR,       # 正文内容
    "book": VARCHAR,          # 书籍/专科
    "chapter": VARCHAR,       # 章节
    "chapter_name": VARCHAR,  # 疾病名
    "section": VARCHAR,       # 小节
    "url": VARCHAR,           # 来源URL
    "chapter_name_dense": FLOAT_VECTOR(1024),  # 疾病名向量
    "section_dense": FLOAT_VECTOR(1024),       # 小节名向量
    "context_dense": FLOAT_VECTOR(1024)        # 正文内容向量（用于检索）
}
```

## API 接口

### 1. 向量检索接口

**URL**: `POST /api/v1/search`

**请求**：
```json
{
    "query": "类风湿关节炎的诊断标准是什么？"
}
```

**响应**：
```json
{
    "query": "类风湿关节炎的诊断标准是什么？",
    "context": "美国风湿病学会（ACR）和欧洲抗风湿病联盟（EULAR）在2010年制定了类风湿性关节炎（RA）的新分类标准...",
    "book": "免疫与风湿性疾病",
    "chapter": "第3章",
    "chapter_name": "类风湿关节炎Rheumatoid Arthritis",
    "section": "Dx诊断",
    "score": 0.8534,
    "url": "data/input/免疫与风湿性疾病/第3章 类风湿关节炎.md"
}
```

**字段说明**：

| 字段 | 类型 | 说明 |
|------|------|------|
| `query` | string | 原始查询 |
| `context` | string | 正文内容 |
| `book` | string | 书籍/专科 |
| `chapter` | string | 章节 |
| `chapter_name` | string | 疾病名称 |
| `section` | string | 小节名称 |
| `score` | float | 相似度分数（0-1） |
| `url` | string | 来源链接 |

---

### 2. RAG 问答接口

**URL**: `POST /api/v1/chat`

**请求**：
```json
{
    "query": "类风湿关节炎怎么治疗？"
}
```

**响应**：
```json
{
    "query": "类风湿关节炎怎么治疗？",
    "context": "类风湿关节炎（Rheumatoid Arthritis, RA）是一种慢性进展性的自身免疫性疾病...（AI生成的完整答案）",
    "book": "免疫与风湿性疾病",
    "chapter": "第3章",
    "chapter_name": "类风湿关节炎Rheumatoid Arthritis",
    "section": "治疗",
    "score": 0.7460,
    "url": "data/input/免疫与风湿性疾病/第3章 类风湿关节炎.md"
}
```

**字段说明**：

| 字段 | 类型 | 说明 |
|------|------|------|
| `query` | string | 原始查询 |
| `context` | string | AI 生成的答案 |
| `book` | string | 主要来源书籍 |
| `chapter` | string | 来源章节 |
| `chapter_name` | string | 来源疾病名称 |
| `section` | string | 来源小节 |
| `score` | float | 主要来源相似度分数 |
| `url` | string | 主要来源链接 |

---

## 快速开始

### 启动服务

```bash
cd milvus_api
python main.py
```

服务运行在 `http://localhost:8001`

### 测试接口

```bash
# 测试检索
python milvus_api_test/test_search.py

# 测试问答
python milvus_api_test/test_chat.py

# 批量测试
python milvus_api_test/test_batch.py
```

### Swagger 文档

访问 `http://localhost:8001/docs` 查看自动生成的 API 文档

---

## 部署到公网

### Agent 平台配置

#### 请求配置

| 配置项 | 值 |
|--------|-----|
| 请求方式 | POST |
| Content-Type | application/json |
| URL | `http://你的服务器IP:8001/api/v1/search` 或 `/api/v1/chat` |

#### 请求体模板

**检索接口**：
```json
{
    "query": "{{用户输入}}"
}
```

**问答接口**：
```json
{
    "query": "{{用户输入}}"
}
```

#### 输出解析

**检索接口** - 提取结果：`$.context`

**问答接口** - 提取答案：`$.context`

---

## 技术栈

- **Web 框架**: FastAPI
- **向量数据库**: Milvus
- **LLM 服务**: 阿里云 DashScope
- **Embedding**: DashScope text-embedding-v4
- **Python 版本**: 3.10+

---

## 依赖包

```
fastapi>=0.100.0
uvicorn>=0.20.0
pymilvus>=2.3.0
dashscope>=1.0.0
pydantic>=2.0.0
requests>=2.28.0
python-dotenv>=1.0.0
```

---

## 代码规范

1. **使用类型提示**（typing 模块）
2. **异常处理**：统一错误响应格式
3. **日志记录**：使用 logging 模块
4. **配置管理**：敏感信息用环境变量
5. **绝对不要导入 OpenAI** - 专门使用阿里云 DashScope

---

## 注意事项

1. **向量维度**：必须是 **1024**
2. **Milvus 字段名**：正文内容字段是 `context`，不是 `text`
3. **向量字段**：检索使用的向量字段是 `context_dense`
4. **端口冲突**：8000 端口可能被 Milvus Attu 占用，默认使用 8001

---

## 现有数据状态

- ✅ Markdown 文件已转换为 JSON
- ✅ 已添加向量字段（1024 维）
- ✅ 已导入 Milvus 数据库（Collection: ferri）
- ✅ API 接口开发完成
- ✅ 已测试通过
