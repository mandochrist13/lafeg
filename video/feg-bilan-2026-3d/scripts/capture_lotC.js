// capture_lotC.js <nom> <url> <largeur css> <échelle> : page entière au format téléphone (lecture seule : rien n'est saisi ni envoyé).
// Sont seulement masqués : le logo et l'en-tête, le bandeau publicitaire, les bulles fixes. Aucun mot n'est changé.
const { chromium } = require('playwright');
(async () => {
  const [,, nom, url, L, E] = process.argv; const O = '/tmp/claude-0/s/484716051818/scratchpad/feg26/_lotC/cap/' + nom; const w = +L, h = Math.round(w * 2.1516);
  const b = await chromium.launch(); const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +E, isMobile: true, hasTouch: true, locale: 'fr-FR', userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1' });
  const p = await c.newPage(); try { await p.goto(url, { waitUntil: 'networkidle', timeout: 45000 }); } catch (e) { console.log(nom, 'goto', e.message.split('\n')[0]); }
  await p.waitForTimeout(1500); let H = await p.evaluate(() => document.body.scrollHeight);
  for (let y = 0; y < H; y += Math.round(h * .6)) { await p.evaluate(y => window.scrollTo(0, y), y); await p.waitForTimeout(260); }
  await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(500);
  const info = await p.evaluate(() => { const L = []; const r = e => { const q = e.getBoundingClientRect(); return [q.x, q.y + scrollY, q.width, q.height].map(v => Math.round(v * 10) / 10); };
    document.querySelectorAll('h1,h2,h3,h4,button,a,img,input,p,span,select').forEach(e => { const t = (e.innerText || e.alt || e.placeholder || '').replace(/\s+/g, ' ').trim().slice(0, 70); const q = r(e); if (t && q[2] > 2 && q[3] > 2) { const s = getComputedStyle(e); L.push([e.tagName, t, ...q, s.fontFamily.slice(0, 40), s.fontSize, s.fontWeight, s.color, (e.currentSrc || '').slice(0, 160)].join(' | ')); } });
    const F = [...document.querySelectorAll('*')].filter(e => getComputedStyle(e).position === 'fixed').map(e => e.tagName + ' ' + (e.className + '').slice(0, 60) + ' ' + r(e)); return { L, F, H: document.body.scrollHeight }; });
  require('fs').writeFileSync(O + '.dom', info.L.join('\n') + '\n\nFIXES\n' + info.F.join('\n'));
  await p.addStyleTag({ content: '*{animation:none!important;transition:none!important;scrollbar-width:none!important}' });
  await p.evaluate(() => { [...document.querySelectorAll('*')].filter(e => getComputedStyle(e).position === 'fixed').forEach(e => { e.style.visibility = 'hidden'; }); }); await p.waitForTimeout(300);
  await p.screenshot({ path: O + '.png', fullPage: true }); console.log(nom, w, 'hauteur css', info.H, await p.title()); await b.close();
})();
