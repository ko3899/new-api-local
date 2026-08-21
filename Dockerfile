# new-api Railway 部署 Dockerfile
# SQLite 模式 — 不需要 PostgreSQL/Redis，单容器运行
FROM calciumion/new-api:latest

# 日志目录
RUN mkdir -p /app/logs

# 数据目录（SQLite 数据库文件）
VOLUME ["/data"]

EXPOSE 3000

CMD ["--log-dir", "/app/logs"]