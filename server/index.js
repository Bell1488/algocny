import 'dotenv/config';

import {createReadStream} from 'node:fs';
import {stat} from 'node:fs/promises';
import {createServer} from 'node:http';
import {request as httpsRequest} from 'node:https';
import {extname, isAbsolute, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';

import {SocksProxyAgent} from 'socks-proxy-agent';

const MAX_BODY_BYTES = 12_000;
const TELEGRAM_TIMEOUT_MS = 15_000;
const MINIMUM_PAYMENT_CNY = 350;
const publicDirectory = resolve(process.cwd(), process.env.PUBLIC_DIR || 'public');

const contentTypes = new Map([
  ['.css', 'text/css; charset=utf-8'],
  ['.html', 'text/html; charset=utf-8'],
  ['.ico', 'image/x-icon'],
  ['.js', 'text/javascript; charset=utf-8'],
  ['.json', 'application/json; charset=utf-8'],
  ['.png', 'image/png'],
  ['.svg', 'image/svg+xml'],
  ['.webp', 'image/webp'],
  ['.woff', 'font/woff'],
  ['.woff2', 'font/woff2']
]);

function json(response, data, status = 200) {
  const body = JSON.stringify(data);
  response.writeHead(status, {
    'Cache-Control': 'no-store',
    'Content-Length': Buffer.byteLength(body),
    'Content-Type': 'application/json; charset=utf-8',
    'X-Content-Type-Options': 'nosniff'
  });
  response.end(body);
}

export function validateProxyUrl(value) {
  if (!value) throw new Error('TELEGRAM_PROXY_URL is not set.');
  const url = new URL(value);
  if (url.protocol !== 'socks5h:') {
    throw new Error('TELEGRAM_PROXY_URL must use the socks5h:// protocol.');
  }
  if (!url.hostname || !url.port) {
    throw new Error('TELEGRAM_PROXY_URL must contain a host and port.');
  }
  return url.toString();
}

function telegramConfiguration() {
  const token = process.env.TELEGRAM_BOT_TOKEN?.trim();
  const chatId = process.env.TELEGRAM_CHAT_ID?.trim();
  if (!token || !chatId) return null;

  try {
    const proxyUrl = validateProxyUrl(process.env.TELEGRAM_PROXY_URL?.trim());
    return {token, chatId, proxyUrl};
  } catch (error) {
    console.error(`[telegram] ${error.message}`);
    return null;
  }
}

function requestOrigin(request) {
  const forwardedProtocol = request.headers['x-forwarded-proto']?.split(',')[0].trim();
  const forwardedHost = request.headers['x-forwarded-host']?.split(',')[0].trim();
  const protocol = forwardedProtocol || (request.socket.encrypted ? 'https' : 'http');
  const host = forwardedHost || request.headers.host;
  return host ? `${protocol}://${host}` : '';
}

function hasAllowedOrigin(request) {
  const origin = request.headers.origin;
  if (!origin) return false;
  const configuredOrigin = process.env.APP_ORIGIN?.trim().replace(/\/$/, '');
  return origin === (configuredOrigin || requestOrigin(request));
}

function readJsonBody(request) {
  return new Promise((resolveBody, rejectBody) => {
    const chunks = [];
    let size = 0;
    let rejected = false;

    request.on('data', chunk => {
      if (rejected) return;
      size += chunk.length;
      if (size > MAX_BODY_BYTES) {
        rejected = true;
        rejectBody(Object.assign(new Error('Body too large'), {statusCode: 413}));
        return;
      }
      chunks.push(chunk);
    });
    request.on('end', () => {
      if (rejected) return;
      try {
        resolveBody(JSON.parse(Buffer.concat(chunks).toString('utf8')));
      } catch {
        rejectBody(Object.assign(new Error('Invalid JSON'), {statusCode: 400}));
      }
    });
    request.on('error', rejectBody);
  });
}

export function validateLeadData(data) {
  if (data?.consent !== true) {
    return 'Подтвердите согласие на обработку персональных данных.';
  }
  if (
    typeof data.contact !== 'string' || data.contact.trim().length < 5 || data.contact.length > 100 ||
    typeof data.message !== 'string' || !data.message.trim() || data.message.length > 3000
  ) {
    return 'Укажите контакт и параметры заявки.';
  }
  if (!['transfers', 'wallets', 'cargo'].includes(data.service)) {
    return 'Выберите услугу.';
  }
  if (data.service !== 'cargo' && (typeof data.amount !== 'number' || !Number.isFinite(data.amount))) {
    return 'Укажите сумму заявки в CNY.';
  }
  if (data.service !== 'cargo' && data.amount < MINIMUM_PAYMENT_CNY) {
    return 'Минимальная сумма заявки — 350 CNY.';
  }
  return null;
}

function sendTelegramMessage(configuration, text) {
  return new Promise((resolveSend, rejectSend) => {
    const body = JSON.stringify({chat_id: configuration.chatId, text});
    const agent = new SocksProxyAgent(configuration.proxyUrl);
    const telegramRequest = httpsRequest({
      agent,
      hostname: 'api.telegram.org',
      method: 'POST',
      path: `/bot${configuration.token}/sendMessage`,
      headers: {
        'Content-Length': Buffer.byteLength(body),
        'Content-Type': 'application/json'
      }
    }, telegramResponse => {
      const chunks = [];
      telegramResponse.on('data', chunk => chunks.push(chunk));
      telegramResponse.on('end', () => {
        let result;
        try {
          result = JSON.parse(Buffer.concat(chunks).toString('utf8'));
        } catch {
          rejectSend(new Error(`Telegram returned invalid JSON (${telegramResponse.statusCode}).`));
          return;
        }

        if (telegramResponse.statusCode < 200 || telegramResponse.statusCode >= 300 || result.ok !== true) {
          rejectSend(new Error(`Telegram rejected the message: ${result.description || telegramResponse.statusCode}`));
          return;
        }
        resolveSend(result);
      });
    });

    telegramRequest.setTimeout(TELEGRAM_TIMEOUT_MS, () => {
      telegramRequest.destroy(new Error('Telegram request timed out.'));
    });
    telegramRequest.on('error', rejectSend);
    telegramRequest.end(body);
  });
}

async function handleLeads(request, response) {
  const configuration = telegramConfiguration();
  if (request.method === 'GET') {
    json(response, {available: Boolean(configuration)});
    return;
  }
  if (request.method !== 'POST') {
    json(response, {error: 'Method not allowed'}, 405);
    return;
  }
  if (!hasAllowedOrigin(request)) {
    json(response, {error: 'Forbidden'}, 403);
    return;
  }
  if (!configuration) {
    json(response, {error: 'Приём заявок пока подключается. Позвоните или напишите менеджеру.'}, 503);
    return;
  }
  if (Number(request.headers['content-length']) > MAX_BODY_BYTES) {
    json(response, {error: 'Слишком длинная заявка.'}, 413);
    return;
  }

  let data;
  try {
    data = await readJsonBody(request);
  } catch (error) {
    if (!response.headersSent) {
      json(response, {error: error.statusCode === 413 ? 'Слишком длинная заявка.' : 'Проверьте данные заявки.'}, error.statusCode || 400);
    }
    return;
  }

  const validationError = validateLeadData(data);
  if (validationError) {
    json(response, {error: validationError}, 400);
    return;
  }

  const message = [
    'Новая заявка с сайта',
    `Контакт: ${data.contact.trim()}`,
    data.message.trim(),
    `Согласие на обработку данных: форма сайта, версия 1. Подтверждено ${new Date().toISOString()}`
  ].join('\n');

  try {
    await sendTelegramMessage(configuration, message);
    json(response, {ok: true});
  } catch (error) {
    console.error(`[telegram] Delivery failed: ${error.message}`);
    json(response, {error: 'Не удалось доставить заявку. Позвоните или попробуйте позже.'}, 502);
  }
}

async function serveStatic(request, response, pathname) {
  if (!['GET', 'HEAD'].includes(request.method)) {
    response.writeHead(405, {'Content-Type': 'text/plain; charset=utf-8'});
    response.end('Method not allowed');
    return;
  }

  let decodedPath;
  try {
    decodedPath = decodeURIComponent(pathname);
  } catch {
    response.writeHead(400, {'Content-Type': 'text/plain; charset=utf-8'});
    response.end('Bad request');
    return;
  }

  const relativePath = decodedPath === '/' ? 'index.html' : decodedPath.replace(/^\/+/, '');
  const filePath = resolve(publicDirectory, relativePath);
  if (isAbsolute(relativePath) || (filePath !== publicDirectory && !filePath.startsWith(publicDirectory + sep))) {
    response.writeHead(403, {'Content-Type': 'text/plain; charset=utf-8'});
    response.end('Forbidden');
    return;
  }

  try {
    const fileStats = await stat(filePath);
    if (!fileStats.isFile()) throw new Error('Not a file');
    const contentType = contentTypes.get(extname(filePath).toLowerCase()) || 'application/octet-stream';
    response.writeHead(200, {
      'Cache-Control': contentType.startsWith('text/html') ? 'no-cache' : 'public, max-age=604800',
      'Content-Length': fileStats.size,
      'Content-Type': contentType,
      'X-Content-Type-Options': 'nosniff'
    });
    if (request.method === 'HEAD') {
      response.end();
      return;
    }
    createReadStream(filePath).pipe(response);
  } catch {
    response.writeHead(404, {'Content-Type': 'text/plain; charset=utf-8'});
    response.end('Not found');
  }
}

export const server = createServer(async (request, response) => {
  const url = new URL(request.url, 'http://localhost');
  if (url.pathname === '/api/leads') {
    await handleLeads(request, response);
    return;
  }
  await serveStatic(request, response, url.pathname);
});

const isMainModule = process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1]);
if (isMainModule) {
  const port = Number(process.env.PORT || 3000);
  const host = process.env.HOST?.trim() || '127.0.0.1';
  server.listen(port, host, () => {
    console.log(`Algokitai server is listening on ${host}:${port}.`);
    if (!telegramConfiguration()) {
      console.warn('Telegram delivery is disabled until bot, chat and socks5h proxy variables are configured.');
    }
  });
}
