@echo off
chcp 65001 >nul
cd /d "H:\项目\本地中转站\new-api-local"

set TZ=Asia/Shanghai
set SESSION_SECRET=local-relay-session-secret-2026
set CRYPTO_SECRET=local-relay-crypto-secret-2026

:: 启动 New API（最小化窗口）
start /min "" "new-api.exe" --port 3000 --log-dir ".\logs"

:: 启动 thinking 字段清理代理（最小化窗口）
start /min "" "node" "proxy_3001.js"

echo New API:  http://localhost:3000
echo Proxy:     http://localhost:3001  (^<- 客户端使用这个)
pause
