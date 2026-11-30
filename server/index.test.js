import assert from 'node:assert/strict';
import test from 'node:test';

process.env.TELEGRAM_BOT_TOKEN = '';
process.env.TELEGRAM_CHAT_ID = '';
process.env.TELEGRAM_PROXY_URL = '';

const {server, validateLeadData, validateProxyUrl} = await import('./index.js');

test('accepts only socks5h proxy URLs with a port', () => {
  assert.equal(
    validateProxyUrl('socks5h://user:pass@proxy.example.com:1080'),
    'socks5h://user:pass@proxy.example.com:1080'
  );
  assert.throws(() => validateProxyUrl('socks5://proxy.example.com:1080'), /socks5h/);
  assert.throws(() => validateProxyUrl('socks5h://proxy.example.com'), /host and port/);
});

test('requires at least 350 CNY for payment requests', () => {
  const lead = {
    contact: '+79990000000',
    message: 'Оплата поставщику',
    consent: true,
    service: 'transfers',
    amount: 349.99
  };

  assert.equal(validateLeadData(lead), 'Минимальная сумма заявки — 350 CNY.');
  assert.equal(validateLeadData({...lead, amount: 350}), null);
  assert.equal(validateLeadData({...lead, service: 'wallets'}), 'Минимальная сумма заявки — 350 CNY.');
  assert.equal(validateLeadData({...lead, service: 'cargo', amount: null}), null);
});

test('serves the site and keeps leads unavailable without configuration', async t => {
  await new Promise(resolveListen => server.listen(0, '127.0.0.1', resolveListen));
  t.after(() => new Promise(resolveClose => server.close(resolveClose)));
  const {port} = server.address();

  const pageResponse = await fetch(`http://127.0.0.1:${port}/contacts.html`);
  assert.equal(pageResponse.status, 200);
  const page = await pageResponse.text();
  assert.match(page, /info@algocny\.pro/);
  assert.match(page, /\+7 934 401-06-94/);

  const statusResponse = await fetch(`http://127.0.0.1:${port}/api/leads`);
  assert.deepEqual(await statusResponse.json(), {available: false});

  const postResponse = await fetch(`http://127.0.0.1:${port}/api/leads`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({contact: '+79990000000', message: 'test', consent: true})
  });
  assert.equal(postResponse.status, 403);
});
