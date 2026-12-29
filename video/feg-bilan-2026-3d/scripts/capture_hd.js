// capture_hd.js <tel|tab|ord> <nom> <url> [hauteurs d'écran] [texte à chercher] : captures haute définition (lecture seule, aucun formulaire envoyé)
const { chromium, devices } = require('playwright');
(async () => {
  const [,, type, nom, url, ecrans, cherche] = process.argv; const O = '/tmp/claude-0/s/484716051818/scratchpad/feg26/ecrans/' + nom + '_' + type;
  const conf = type === 'tel' ? devices['iPhone 13'] : type === 'tab' ? devices['iPad Pro 11'] : { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 };
  const b = await chromium.launch(); const c = await b.newContext({ ...conf, locale: 'fr-FR' }); const p = await c.newPage();
  try { await p.goto(url, { waitUntil: 'networkidle', timeout: 45000 }); } catch (e) { console.log(nom, type, 'goto', e.message.split('\n')[0]); }
  await p.waitForTimeout(1500); const { width, height } = p.viewportSize();
  let H = await p.evaluate(() => document.body.scrollHeight);
  for (let y = 0; y < Math.min(H, height * (+(ecrans||3) + 1)); y += Math.round(height / 2)) { await p.evaluate(y => window.scrollTo(0, y), y); await p.waitForTimeout(280); }
  if (cherche) { const i = p.locator('input[type=text], input[type=search], input:not([type])').first(); try { await i.scrollIntoViewIfNeeded({ timeout: 4000 }); await i.fill(cherche, { timeout: 4000 }); await p.waitForTimeout(2500); console.log(nom, 'recherche tapée'); } catch (e) { console.log(nom, 'pas de champ', e.message.split('\n')[0]); } }
  await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(700); H = await p.evaluate(() => document.body.scrollHeight);
  await p.screenshot({ path: O + '.png' });
  const h = Math.min(H, height * +(ecrans||3)); await p.setViewportSize({ width, height: h }); await p.waitForTimeout(900);
  await p.screenshot({ path: O + '_long.png' });
  require('fs').writeFileSync(O + '.txt', await p.evaluate(() => document.body.innerText));
  require('fs').writeFileSync(O + '.liens', (await p.evaluate(() => [...document.querySelectorAll('a')].map(a => a.href + '  |  ' + a.innerText.replace(/\s+/g, ' ')))).join('\n'));
  console.log(nom, type, 'hauteur', H, 'capture', h, await p.title()); await b.close();
})();
