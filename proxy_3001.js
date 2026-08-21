#!/usr/bin/env node
/**
 * 本地反向代理：监听 3001，转发到 3000，并移除请求体中的 thinking 字段。
 * 用于解决客户端发送 thinking.budget_tokens 导致上游返回 400 的问题。
 * 带详细请求/响应日志，方便排查客户端问题。
 */

const http = require('http');
const fs = require('fs');
const path = require('path');

const LISTEN_HOST = process.env.PROXY_LISTEN_HOST || '0.0.0.0';
const LISTEN_PORT = parseInt(process.env.PROXY_LISTEN_PORT || '3001', 10);
const TARGET_HOST = process.env.PROXY_TARGET_HOST || 'localhost';
const TARGET_PORT = parseInt(process.env.PROXY_TARGET_PORT || '3000', 10);

const LOG_FILE = path.join(__dirname, 'proxy_requests.log');

function log(msg) {
  const ts = new Date().toISOString();
  const line = `[${ts}] ${msg}`;
  console.log(line);
  fs.appendFileSync(LOG_FILE, line + '\n');
}

function logObj(label, obj, maxLen = 2000) {
  let s;
  try {
    s = JSON.stringify(obj, null, 2);
  } catch {
    s = String(obj);
  }
  if (s.length > maxLen) s = s.substring(0, maxLen) + '... (truncated)';
  log(label + ':\n' + s);
}

const server = http.createServer((clientReq, clientRes) => {
  const chunks = [];
  clientReq.on('data', chunk => chunks.push(chunk));
  clientReq.on('end', () => {
    let body = Buffer.concat(chunks);
    const bodyStr = body.toString('utf8');

    log(`>>> ${clientReq.method} ${clientReq.url}`);
    logObj('>>> headers', clientReq.headers);
    if (bodyStr) {
      let displayBody = bodyStr;
      if (displayBody.length > 3000) displayBody = displayBody.substring(0, 3000) + '... (truncated)';
      log('>>> body:\n' + displayBody);
    }

    // 需要 thinking 的模型（原始名和别名）
    const THINKING_MODELS = new Set([
      'kimi-k2.7-code', 'minimax-m2.7', 'minimax-m2.5',
      // 推理类别名
      'o1', 'o1-mini', 'o1-preview', 'o3', 'o3-mini', 'o3-mini-high', 'o4-mini',
      'deepseek-r1', 'deepseek-reasoner', 'deepseek-r1-zero',
      'claude-3-5-sonnet', 'claude-3-5-sonnet-20240620', 'claude-3-5-sonnet-20241022',
      'claude-sonnet-4', 'claude-sonnet-4-20250514',
      'claude-3-7-sonnet', 'claude-3-7-sonnet-20250219',
    ]);

    // 对 chat completions 请求，删除会导致上游报错的 thinking / reasoning 相关字段
    if (clientReq.method === 'POST' && (clientReq.url === '/v1/chat/completions' || clientReq.url === '/v1/chat/completions/')) {
      try {
        const data = JSON.parse(bodyStr);
        if (data && typeof data === 'object') {
          const fieldsToStrip = ['thinking', 'thinking_budget_tokens', 'reasoning_effort', 'reasoning', 'enable_thinking', 'deep_thinking'];
          const stripped = [];
          for (const f of fieldsToStrip) {
            if (f in data) { stripped.push(f); delete data[f]; }
          }
          if (stripped.length > 0) log('>>> stripped fields: ' + stripped.join(', '));

          // 对非 thinking 模型注入 thinking=false（加速响应，减少不必要的推理）
          const model = data.model || '';
          if (model && !THINKING_MODELS.has(model)) {
            data.thinking = false;
            log('>>> injected thinking=false for model: ' + model);
          } else if (model) {
            log('>>> thinking model, no override: ' + model);
          }
        }
        body = Buffer.from(JSON.stringify(data), 'utf8');
      } catch (e) {
        log('>>> JSON parse failed, forwarding as-is: ' + e.message);
      }
    }

    const headers = { ...clientReq.headers };
    delete headers.host;
    delete headers['content-length'];
    headers['Content-Length'] = String(body.length);

    const options = {
      hostname: TARGET_HOST,
      port: TARGET_PORT,
      path: clientReq.url,
      method: clientReq.method,
      headers,
      timeout: 300000,
    };

    const proxyReq = http.request(options, (proxyRes) => {
      log(`<<< status: ${proxyRes.statusCode}`);

      // 收集响应体开头部分用于日志（仅非流式或错误时）
      const respChunks = [];
      const isStream = proxyRes.headers['content-type'] && proxyRes.headers['content-type'].includes('text/event-stream');
      const isError = proxyRes.statusCode >= 400;

      clientRes.writeHead(proxyRes.statusCode, proxyRes.headers);

      proxyRes.on('data', (chunk) => {
        clientRes.write(chunk);
        if (isError || (!isStream && respChunks.length < 10)) {
          respChunks.push(chunk);
        }
      });

      proxyRes.on('end', () => {
        clientRes.end();
        if (isError) {
          const respBody = Buffer.concat(respChunks).toString('utf8').substring(0, 2000);
          log('<<< error body:\n' + respBody);
        }
        log(`<<< done (${clientReq.method} ${clientReq.url})`);
      });
    });

    proxyReq.on('error', (err) => {
      log('<<< upstream error: ' + err.message);
      if (!clientRes.headersSent) {
        clientRes.writeHead(502, { 'Content-Type': 'application/json' });
      }
      clientRes.end(JSON.stringify({ error: err.message }));
    });

    proxyReq.on('timeout', () => {
      log('<<< upstream timeout');
      proxyReq.destroy();
    });

    proxyReq.write(body);
    proxyReq.end();
  });
});

server.on('error', (err) => {
  log('SERVER ERROR: ' + err.message);
  process.exit(1);
});

server.listen(LISTEN_PORT, LISTEN_HOST, () => {
  log(`Listening on ${LISTEN_HOST}:${LISTEN_PORT} -> ${TARGET_HOST}:${TARGET_PORT}`);
  log(`Request log: ${LOG_FILE}`);
});
