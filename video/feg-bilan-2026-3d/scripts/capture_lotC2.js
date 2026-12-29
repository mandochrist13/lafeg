// capture_lotC2.js : pages réelles au format téléphone, sans bandeau publicitaire, sans logo, sans bulles (lecture seule ; aucun mot changé)
// node capture_lotC2.js textes|fin|salles|cv <largeur css> <échelle>
const { chromium } = require('playwright'); const fs = require('fs');
const U = { textes: 'https://guide-numerique.lafeg.ga/textes-juridiques', fin: 'https://guide-numerique.lafeg.ga/institutions-financieres', salles: 'https://location-salle.lafeg.ga/', cv: 'https://cv-theque.lafeg.ga/' };
(async () => {
  const [,, q, L, E] = process.argv; const O = '/tmp/claude-0/s/484716051818/scratchpad/feg26/_lotC/cap/' + q + '_net'; const w = +L, h = Math.round(w * 2.1516);
  const b = await chromium.launch(); const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +E, isMobile: true, hasTouch: true, locale: 'fr-FR', userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1' });
  const p = await c.newPage(); try { await p.goto(U[q], { waitUntil: 'networkidle', timeout: 45000 }); } catch (e) { console.log('goto', e.message.split('\n')[0]); }
  await p.waitForTimeout(1200); const H = await p.evaluate(() => document.body.scrollHeight);
  for (let y = 0; y < H; y += Math.round(h * .6)) { await p.evaluate(y => window.scrollTo(0, y), y); await p.waitForTimeout(220); }
  await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(400); await p.addStyleTag({ content: '*{animation:none!important;transition:none!important;scrollbar-width:none!important}' });
  const log = await p.evaluate(q => { const J = []; const cs = e => getComputedStyle(e);
    [...document.querySelectorAll('*')].filter(e => cs(e).position === 'fixed').forEach(e => { e.style.setProperty('display', 'none', 'important'); J.push('fixe ' + e.tagName); });
    document.querySelectorAll('img').forEach(i => { const u = i.currentSrc || i.src; if (/annonces\//.test(u)) { let e = i; while (e.parentElement && e.parentElement.getBoundingClientRect().height < 260 && e.parentElement !== document.body) e = e.parentElement; e.style.setProperty('display', 'none', 'important'); J.push('pub ' + e.tagName + ' ' + (e.className + '').slice(0, 50)); }
      if (/logo-feg|logo_blanc|logo/i.test(u) && !/entreprise/.test(u)) { i.style.setProperty('display', 'none', 'important'); J.push('logo ' + u.slice(-40)); } });
    document.querySelectorAll('section > div.absolute').forEach(d => { if (/bank.jpg/.test(getComputedStyle(d).backgroundImage)) { d.style.setProperty('display', 'none', 'important'); J.push('photo de banque'); } }); return J; }, q);
  console.log(log.join('\n')); await p.waitForTimeout(400);
  const dom = await p.evaluate(() => [...document.querySelectorAll('h1,h2,h3,h4,button,a,img,input,p,span')].map(e => { const r = e.getBoundingClientRect(); const t = (e.innerText || e.alt || e.placeholder || '').replace(/\s+/g, ' ').trim().slice(0, 60); return [e.tagName, t, Math.round(r.x * 10) / 10, Math.round((r.y + scrollY) * 10) / 10, Math.round(r.width * 10) / 10, Math.round(r.height * 10) / 10].join(' | '); }).filter(x => !/\| 0 \| 0$/.test(x)).join('\n'));
  fs.writeFileSync(O + '.dom', dom); await p.screenshot({ path: O + '.png', fullPage: true, clip: { x: 0, y: 0, width: w, height: Math.min(await p.evaluate(() => document.body.scrollHeight), 3300) } }); console.log(q, 'ok'); await b.close();
})();
