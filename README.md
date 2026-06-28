# My Agent Service Toolkit

一个从零开始搭建的 AI Agent 产品骨架项目，采用前后端分离和独立 `agents` 模块设计。

## 目录结构

```text
frontend/   Next.js 前端
backend/    FastAPI 后端
agents/     独立 Agent 模块
database/   SQL 初始化与迁移文件
infra/      Docker Compose 与基础设施配置
```

## 当前阶段

- 已初始化 `Next.js` 前端目录
- 已初始化 `FastAPI` 后端骨架
- 已初始化 `agents` 模块目录，并接入后端占位 Agent 调用
- 已提供 `Postgres` 初始化 SQL 与 `Docker Compose` 骨架

## 本地运行

### 方式一：Docker Compose

在仓库根目录执行：

```bash
docker compose -f infra/docker-compose.yml up --build
```

启动后默认地址：

- 前端：`http://localhost:3000`
- 后端：`http://localhost:8000`
- 数据库：`localhost:5433`

如果本机访问 `docker.io` 较慢，可以先复制根目录 `.env.example` 为 `.env`，再改：

```env
POSTGRES_IMAGE=docker.m.daocloud.io/library/postgres:16
PYTHON_BASE_IMAGE=docker.m.daocloud.io/library/python:3.12-slim
NODE_BASE_IMAGE=docker.m.daocloud.io/library/node:20-bookworm-slim
```

### 方式二：分别启动

后端：

```bash
cd backend
pip install -e . 
uvicorn app.main:app --reload
```

如需让后端直接导入独立 `agents` 模块，额外安装：

```bash
cd agents
pip install -e .
```

前端：

```bash
cd frontend
npm install
npm run dev
```

## 下一步

- 接入真实模型与流式分片输出
- 实现前端登录页、聊天页和会话侧边栏
- 补充 Alembic 迁移和运行记录
- 增加自动化测试与 CI
