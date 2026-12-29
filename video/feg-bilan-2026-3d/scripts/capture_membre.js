// capture_membre.js : le formulaire de l'Espace membres, au format téléphone, sans les logos flottants ni la ligne de contact (cadrage du film) ; rien n'est saisi ni envoyé
const { chromium, devices } = require('playwright');
(async () => {
  const O = '/tmp/claude-0/s/484716051818/scratchpad/feg26/ecrans/'; const b = await chromium.launch(); const c = await b.newContext({ ...devices['iPhone 13'], viewport: { width: 390, height: 844 }, deviceScaleFactor: 4, locale: 'fr-FR' }); const p = await c.newPage();
  await p.goto('https://feg-adherent.vercel.app/', { waitUntil: 'networkidle', timeout: 45000 }); await p.waitForTimeout(1500);
  const info = await p.evaluate(() => { const inp = document.querySelector('input'); let carte = inp; while (carte && !(/Espace Membres/.test(carte.innerText || ''))) carte = carte.parentElement; const garde = carte;
    const cache = []; document.querySelectorAll('img').forEach(i => { if (!garde.contains(i)) { let e = i; for (let k = 0; k < 3 && e.parentElement && !e.parentElement.contains(garde); k++) e = e.parentElement; e.style.visibility = 'hidden'; cache.push(i.alt); } });
    [...garde.querySelectorAll('p,div,a')].filter(e => /support technique|Identifiants oubli/.test(e.innerText || '') && !e.querySelector('input')).forEach(e => { e.style.visibility = 'hidden'; }); const r = e => { const q = e.getBoundingClientRect(); return [q.x, q.y, q.width, q.height].map(v => Math.round(v * 10) / 10); };
    return { cache, carte: r(garde), champs: [...document.querySelectorAll('input')].map(i => ({ ph: i.placeholder, r: r(i), police: getComputedStyle(i).fontFamily.slice(0, 60), taille: getComputedStyle(i).fontSize })) }; });
  console.log(JSON.stringify(info)); await p.waitForTimeout(300); await p.screenshot({ path: O + 'membre_film.png' });
  // le même, champs vides (l'exemple gris s'efface) : seul l'exemple est masqué
  await p.evaluate(() => document.querySelectorAll('input').forEach(i => { i.placeholder = ''; })); await p.waitForTimeout(200); await p.screenshot({ path: O + 'membre_film_vide.png' }); await b.close();
})();
