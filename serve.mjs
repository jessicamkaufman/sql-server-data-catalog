// Servidor estático mínimo (sem dependências) para rodar a demonstração localmente.
// Uso: node serve.mjs [porta]   →   http://localhost:5174
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const raiz = resolve(fileURLToPath(new URL('.', import.meta.url)));
const porta = Number(process.argv[2]) || 5174;
const tipos = { '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.png': 'image/png' };

createServer(async (req, res) => {
  const url = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const arq = normalize(join(raiz, url === '/' ? 'index.html' : url));
  if (!arq.startsWith(raiz) || arq.endsWith('serve.mjs')) { res.writeHead(403).end('403'); return; }
  try {
    const dados = await readFile(arq);
    res.writeHead(200, { 'Content-Type': tipos[extname(arq)] || 'application/octet-stream', 'Cache-Control': 'no-store' }).end(dados);
  } catch { res.writeHead(404).end('404'); }
}).listen(porta, '127.0.0.1', () => console.log(`Catálogo InovaPro em http://localhost:${porta}`));
