# new-api Railway 部署 Dockerfile
# SQLite 单容器模式 — 无需 PostgreSQL/Redis
# 部署后首次打开网页即初始化管理员账号
FROM calciumion/new-api:latest

# 日志目录
RUN mkdir -p /app/logs

# 环境变量
# SQL_DSN 指向 Railway 持久卷 /data，重启不丢数据
ENV SQL_DSN="/data/new-api.db"
ENV SESSION_SECRET="railway-new-api-session-secret"
ENV CRYPTO_SECRET="railway-new-api-crypto-secret"
ENV ERROR_LOG_ENABLED="true"
ENV BATCH_UPDATE_ENABLED="true"

EXPOSE 3000

CMD ["--log-dir", "/app/logs"]