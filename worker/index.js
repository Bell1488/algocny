export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/leads') {
      const json = (data, status=200) => Response.json(data,{status,headers:{'Cache-Control':'no-store'}});
      // Cloudflare-style Workers cannot use this project's SOCKS5H transport.
      // Telegram delivery is intentionally available only from server/index.js.
      if (request.method === 'GET') return json({available:false});
      if (request.method !== 'POST') return json({error:'Method not allowed'},405);
      return json({error:'Отправка заявок доступна только через сервер с настроенным SOCKS5H-прокси.'},503);
    }
    if (!['GET','HEAD'].includes(request.method)) return new Response('Method not allowed',{status:405});
    const key=url.pathname==='/' ? '/index.html' : url.pathname;
    const asset=ASSETS[key];
    if(!asset) return new Response('Not found',{status:404});
    return new Response(request.method==='HEAD'?null:Uint8Array.from(atob(asset.data),c=>c.charCodeAt(0)),{headers:{'Content-Type':asset.type,'X-Content-Type-Options':'nosniff'}});
  }
};
