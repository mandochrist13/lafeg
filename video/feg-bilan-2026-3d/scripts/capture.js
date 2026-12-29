const { chromium } = require('playwright');
(async () => {
  const [,, url, out, w, h] = process.argv;
  const b = await chromium.launch(); const c = await b.newContext({ viewport: { width: +(w||1440), height: +(h||900) }, deviceScaleFactor: 1, locale: 'fr-FR', ignoreHTTPSErrors: false });
  const p = await c.newPage(); const reqs = []; p.on('response', r => reqs.push(r.status() + ' ' + r.url()));
  try { await p.goto(url, { waitUntil: 'networkidle', timeout: 60000 }); } catch (e) { console.log('goto', e.message.split('\n')[0]); }
  await p.waitForTimeout(2500);
  const H = await p.evaluate(() => document.body.scrollHeight); console.log('titre', await p.title(), 'hauteur', H, 'url', p.url());
  for (let y = 0; y < H; y += 500) { await p.evaluate(y => window.scrollTo(0, y), y); await p.waitForTimeout(250); }
  await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(600);
  await p.screenshot({ path: out + '.png', fullPage: true });
  require('fs').writeFileSync(out + '.txt', await p.evaluate(() => document.body.innerText));
  require('fs').writeFileSync(out + '.liens', (await p.evaluate(() => [...document.querySelectorAll('a')].map(a => a.href + '  |  ' + a.innerText.replace(/\s+/g, ' ')))).join('\n'));
  console.log(reqs.slice(0, 60).join('\n')); await b.close();
})();
