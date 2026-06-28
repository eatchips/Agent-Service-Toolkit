# database

当前目录用于存放数据库初始化脚本和后续迁移文件。

## 文件说明

- `init.sql`：本地 `Postgres` 容器首次启动时执行的初始化脚本。
- `migrations/`：预留给 Alembic 或手写迁移脚本。

## 当前策略

- 第一阶段使用 `init.sql` + 后端启动时 `create_all()`，保证本地骨架能快速跑起来。
- 第二阶段切换到 Alembic 作为唯一数据库变更入口。
