# rag-kb-assistant

基于大模型的 PDF 知识库问答助手（开发中）。目标：上传文档 → 提问 → 基于文档内容回答，并给出引用来源。

## 当前进度

- [x] 文档预处理：批量重命名、关键词提取
- [x] 数据处理：NumPy 数组与 Pandas 表格基础
- [x] HTTP 基础：请求、状态码、超时与重试
- [x] FastAPI 最小服务：/health 与 /ask（占位答案）
- [ ] 接入大模型 API（下一步）
- [ ] 向量化与检索（Chroma）
- [ ] RAG 全链路与网页界面

## 目录结构

- scripts/ : 命令行工具（batch_rename / extract_keywords / api_probe）
- api/ : FastAPI 服务（main.py）
- notes/ : 学习练习与踩坑记录
- data/sample/ : 测试样本文件
- sql/ : SQL 练习

## 本地运行

1. 建虚拟环境：python -m venv .venv
2. 激活：source .venv/Scripts/activate （Windows Git Bash）
3. 安装依赖：python -m pip install fastapi uvicorn requests numpy pandas
4. 启动服务：uvicorn api.main:app --reload
5. 浏览器打开：http://127.0.0.1:8000/health

## 说明

这是一个学习项目，按 39 天计划推进。项目开发中，README 将持续更新。
