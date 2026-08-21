@echo off
chcp 65001 >nul
cd /d "H:\项目\本地中转站\new-api-local"
start /min "" "node" "proxy_3001.js"
echo Proxy started on http://localhost:3001 -> http://localhost:3000
