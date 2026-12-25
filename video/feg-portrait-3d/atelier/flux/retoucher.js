export const meta = {
  name: 'retoucher-plans-3d',
  description: 'Dernières retouches de plans jugés prêts : la courte liste du second avis, avec le moins de calcul possible, puis un contrôle des seules zones retouchées',
  phases: [{ title: 'Retoucher' }, { title: 'Contrôler' }],
}
const B = '/tmp/claude-0/s/484716051818/scratchpad/b3d'
const REGLES = `Règles de la machine : 4 cœurs et 15 Go partagés avec d'autres constructeurs et avec les rendus finaux ; le calcul est la ressource rare : une épreuve = une ou deux images, en 960x402 à 8 échantillons (ou, plus rapide encore, une fenêtre du cadre en 1600x670 : variable d'environnement BORD=x0,y0,x1,y1, entre 0 et 1, y vers le bas) ; ne recalculez jamais une image que vous avez déjà ; ce qui se règle à la finition (plans/<plan>_fini.py) se règle à la finition, sans recalcul (venv/bin/python tools/fini.py <plan> <images> [dossier des EXR] [dossier de sortie]). Épreuves par ./ep.sh <plan> <images> <LxH> <échantillons> seulement (elle fait la file) : lancez-la en arrière-plan (setsid nohup … > /dev/null 2>&1 &) puis attendez la ligne TERMINE dans out/<plan>.log par petites attentes de moins de 50 s ; aucune commande de premier plan de plus d'une minute. N'écrivez que dans plans/<plan>*, epreuves/<plan>*, out/<plan>*. Ne modifiez jamais tools/, les autres plans, final/, fini/, file/, ni le dépôt /home/user/lafeg. N'arrêtez que vos propres processus, par leur numéro. Ne supprimez rien que vous n'avez pas créé ; gardez une copie de chaque fichier avant de le changer (out/<plan>_avant_retouche/). Aucun téléchargement. Aucun visage, aucune marque, aucun bâtiment officiel reconnaissable. Travaillez seul (pas de sous-agents, pas de workflow).`
const RENDU = { type: 'object', properties: {
  fait: { type: 'array', items: { type: 'object', properties: { point: { type: 'string' }, comment: { type: 'string' }, image: { type: 'string', description: 'chemin absolu de l’image regardée qui le montre' } }, required: ['point', 'comment', 'image'] } },
  ecarte: { type: 'array', items: { type: 'string' }, description: 'remarques non appliquées et pourquoi' },
  rendu_final_change: { type: 'string', description: 'vide si les commandes du rendu final n’ont pas changé, sinon les nouvelles commandes exactes' },
  reste: { type: 'array', items: { type: 'string' } } }, required: ['fait', 'ecarte', 'rendu_final_change', 'reste'] }
const AVIS = { type: 'object', properties: {
  regressions: { type: 'array', items: { type: 'object', properties: { ou: { type: 'string' }, quoi: { type: 'string' }, remede: { type: 'string' } }, required: ['ou', 'quoi', 'remede'] } },
  mieux: { type: 'boolean', description: 'vrai si les images retouchées sont meilleures que celles d’avant, sans rien perdre' },
  avis: { type: 'string' } }, required: ['regressions', 'mieux', 'avis'] }
const res = await pipeline(args.plans,
  x => agent(`Vous faites les dernières retouches du plan ${x.p} d'un film court en 3D réaliste (Blender 5.3 Cycles). Le plan est jugé prêt : la scène, la caméra, les instants et les couleurs générales sont validés, et le rendu final est déjà dans la file. Il s'agit d'enlever les derniers petits défauts, sans rien risquer.
Dossier : ${B} (commencez vos commandes par « cd ${B} »).
La liste vient du second avis : lancez « python3 out/avis.py ${x.run} » et lisez-la en entier, puis plans/${x.p}.md, plans/${x.p}.py, plans/${x.p}_commun.py s'il existe, plans/${x.p}_fini.py, et les preuves epreuves/${x.p}/preuves/*.jpg avec l'outil Read.
Décisions déjà prises : ${x.notes}
Appliquez les points un par un ; après chacun, regardez l'image à 100 % avant de passer au suivant. Un point qui n'améliore pas nettement l'image est annulé. Environ trente minutes.
${REGLES}
Terminez en remplaçant les preuves de epreuves/${x.p}/preuves/ que vous avez refaites (mêmes noms ; gardez les anciennes dans out/${x.p}_avant_retouche/), et en notant les changements dans plans/${x.p}.md, sans texte à trous.`, { label: `retoucher:${x.p}`, phase: 'Retoucher', schema: RENDU, effort: 'high' }).then(r => ({ p: x.p, r })),
  y => agent(`Contrôle rapide du plan ${y.p} d'un film court en 3D réaliste. Un artiste vient de faire de petites retouches sur un plan déjà jugé prêt. Dites si l'image y a gagné et si quelque chose s'est abîmé.
Dossier : ${B}. Images d'avant : out/${y.p}_avant_retouche/ (JPEG ou PNG) ; images d'après : epreuves/${y.p}/preuves/. Comparez-les avec l'outil Read, en entier puis à 100 % sur les zones retouchées (recadrages dans out/${y.p}_controle/, que vous créez). Compte rendu de l'artiste : ${JSON.stringify(y.r)}.
Aucun calcul Blender, aucun fichier modifié hors de votre dossier, aucune suppression, commandes de moins d'une minute, pas de sous-agents. Ne signalez que de vraies régressions, visibles à vitesse normale.`, { label: `contrôler:${y.p}`, phase: 'Contrôler', schema: AVIS, effort: 'medium' }).then(a => ({ ...y, a })))
return res
