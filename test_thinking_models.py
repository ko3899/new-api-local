import http.client
import json

API_KEY = 'PBdvxUVOQzGQLcLRt2QxQ5zeut7CeL4bFCuBJvls4sl2NI06'
HOST = 'localhost'
PORT = 3000

models = [
    'deepseek-v4-flash','deepseek-v4-pro','glm-5','glm-5.1','minimax-m2.7',
    'kimi-k2.5','kimi-k2.6','minimax-m2.5','mimo-v2.5-pro','qwen3.7-max',
    'kimi-k2.7-code','glm-5.2','qwen3.8-max','deepseek-v4-flash-0731',
    'seed-2.1-turbo','seed-2.1-pro','deepseek-v4-pro-0813'
]

for model in models:
    body = json.dumps({
        'model': model,
        'messages': [{'role': 'user', 'content': 'hi'}],
        'thinking': False,
        'stream': False,
        'max_tokens': 20,
    }, ensure_ascii=False)
    headers = {
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json',
        'Content-Length': str(len(body)),
    }
    try:
        conn = http.client.HTTPConnection(HOST, PORT, timeout=30)
        conn.request('POST', '/v1/chat/completions', body=body, headers=headers)
        resp = conn.getresponse()
        data = resp.read().decode('utf-8', errors='replace')
        conn.close()
        if resp.status == 200:
            print(f"[OK thinking=false] {model}: 200")
        else:
            # try to extract error message
            try:
                msg = json.loads(data)['error']['message']
            except Exception:
                msg = data[:120]
            print(f"[FAIL thinking=false] {model}: {resp.status} {msg}")
    except Exception as e:
        print(f"[ERR] {model}: {e}")
