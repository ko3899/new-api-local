const http = require('http');
const https = require('https');
const url = require('url');

const server = http.createServer((req, res) => {
  const chunks = [];
  req.on('data', c => chunks.push(c));
  req.on('end', () => {
    const body = Buffer.concat(chunks);
    console.log('\n--- REQUEST ---');
    console.log(req.method, req.url);
    console.log('headers:', JSON.stringify(req.headers, null, 2));
    console.log('body:', body.toString('utf8'));

    const targetUrl = url.parse('https://tokenrhythm.studio' + req.url);
    const options = {
      hostname: targetUrl.hostname,
      port: 443,
      path: targetUrl.path,
      method: req.method,
      headers: { ...req.headers },
    };
    // set correct host
    options.headers.host = 'tokenrhythm.studio';

    const proxyReq = https.request(options, (proxyRes) => {
      console.log('--- RESPONSE STATUS:', proxyRes.statusCode, '---');
      res.writeHead(proxyRes.statusCode, proxyRes.headers);
      proxyRes.pipe(res);
    });
    proxyReq.on('error', (err) => {
      console.error('upstream error:', err.message);
      res.writeHead(502);
      res.end(JSON.stringify({ error: err.message }));
    });
    proxyReq.write(body);
    proxyReq.end();
  });
});

server.listen(3002, '127.0.0.1', () => {
  console.log('Logger proxy listening on 127.0.0.1:3002 -> https://tokenrhythm.studio');
});
