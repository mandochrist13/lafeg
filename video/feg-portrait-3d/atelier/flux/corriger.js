export const meta = {
  name: 'corriger-film-3d',
  description: 'Corrections décidées après la revue du brouillon : un artisan par sujet, puis un contrôle à froid',
  phases: [{ title: 'Corriger' }, { title: 'Contrôler' }],
}
const B = '/tmp/claude-0/s/484716051818/scratchpad/b3d'
const REGLES = `Règles de la machine : 4 cœurs et 15 Go partagés avec d'autres artisans et avec les rendus finaux, qui tournent en ce moment ; le calcul est la ressource rare : ne calculez que le strict nécessaire, en fenêtre (variable d'environnement BORD=x0,y0,x1,y1, entre 0 et 1, y vers le bas) dès que c'est possible. Tout ce qui dure plus d'une minute part en arrière-plan (setsid nohup … > journal 2>&1 &), puis petites attentes de moins de 50 s ; aucune commande de premier plan de plus d'une minute. Blender : toujours « nice -n 5 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python … », un seul Blender à la fois pour vous, et seulement s'il reste 4500 Mo de mémoire disponible (awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo). Python : venv/bin/python (cv2, numpy, OpenEXR, soundfile) ; python3 -I pour lire un fichier téléchargé. Il reste environ 10 Go de disque : n'en prenez pas plus de 1,5. Ne modifiez jamais tools/, les autres plans, final/, file/, ni le dépôt /home/user/lafeg, sauf ce que votre consigne autorise. N'arrêtez que vos propres processus, par leur numéro. Ne supprimez rien que vous n'avez pas créé ; gardez une copie de chaque fichier avant de le changer (out/<sujet>_avant/). Aucune marque, aucun bâtiment officiel reconnaissable, aucun visage. Travaillez seul (pas de sous-agents, pas de workflow). Regardez vos images avec l'outil Read, en entier puis à 100 %.`
const RENDU = { type: 'object', properties: {
  fait: { type: 'array', items: { type: 'object', properties: { point: { type: 'string' }, comment: { type: 'string' }, preuve: { type: 'string', description: 'chemin absolu de l’image regardée ou mesure chiffrée qui le montre' } }, required: ['point', 'comment', 'preuve'] } },
  commandes: { type: 'string', description: 'les commandes exactes qui restent à lancer (vide si aucune)' },
  fichiers: { type: 'array', items: { type: 'string' }, description: 'fichiers changés ou créés' },
  reste: { type: 'array', items: { type: 'string' }, description: 'ce qui n’est pas fait, pas vérifié, ou à surveiller' } }, required: ['fait', 'commandes', 'fichiers', 'reste'] }
const AVIS = { type: 'object', properties: {
  defauts: { type: 'array', items: { type: 'object', properties: { ou: { type: 'string' }, quoi: { type: 'string' }, gravite: { type: 'string', enum: ['bloquant', 'gênant', 'mineur'] }, remede: { type: 'string' } }, required: ['ou', 'quoi', 'gravite', 'remede'] } },
  pret: { type: 'boolean' }, avis: { type: 'string' } }, required: ['defauts', 'pret', 'avis'] }
return await pipeline(args.sujets,
  x => agent(`Vous corrigez un point précis d'un court métrage en 3D réaliste (portrait du président de la Fédération des Entreprises du Gabon ; 16 plans, 24 images par seconde, images de 1920x1080 avec bandes noires, image utile des lignes 138 à 942). Le film est presque fini ; les plans sont validés. Changez seulement ce qui est demandé : tout le reste doit rester identique.
Dossier : ${B} (commencez chaque commande par « cd ${B} »). Pour les outils de l'atelier : CHEATSHEET.md (à parcourir), et plans/<plan>.md pour chaque plan. Les décisions communes à tous les artisans sont dans son2/CORRECTIONS.md : lisez-le en premier.

VOTRE SUJET : ${x.titre}
${x.consigne}

${REGLES}
Terminez en notant vos changements dans les fichiers .md concernés (phrases courtes, sans texte à trous), puis rendez votre compte rendu : ce qui est fait, avec la preuve regardée ; ce qui reste.`, { label: `corriger:${x.nom}`, phase: 'Corriger', schema: RENDU, effort: 'high' }).then(r => ({ nom: x.nom, r })),
  (y, x) => (!y || !y.r || !x.controle) ? y : agent(`Contrôle à froid d'une correction dans un court métrage en 3D réaliste. Un artisan vient de finir ; vous n'avez pas travaillé avec lui. Cherchez ce qui cloche encore, sans complaisance, mais ne signalez que ce qui se voit ou s'entend à vitesse normale, ou ce qui casserait la suite.
Dossier : ${B}. Sujet : ${x.titre}. Ce qui était demandé : ${x.consigne}
Compte rendu de l'artisan : ${JSON.stringify(y.r)}
À contrôler en particulier : ${x.controle}
Aucun calcul Blender, aucun fichier modifié hors de out/${x.nom}_controle/ (que vous créez), aucune suppression, commandes de moins d'une minute, pas de sous-agents. Regardez les images avec l'outil Read, en entier puis à 100 % sur les zones changées.`, { label: `contrôler:${y.nom}`, phase: 'Contrôler', schema: AVIS, effort: 'medium' }).then(a => ({ ...y, a })))
