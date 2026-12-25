export const meta = {
  name: 'construire-plans-3d',
  description: 'Construit des plans du film 3D : constructeur, critique à froid, correcteur, seconde critique, dernière passe',
  phases: [{ title: 'Construire' }, { title: 'Critiquer' }, { title: 'Corriger' }, { title: 'Contrôler' }],
}
const B = '/tmp/claude-0/s/484716051818/scratchpad/b3d'
const PLANS = args.plans
const LIRE = `Dossier de travail : ${B} (tous les chemins ci-dessous y sont relatifs ; écrivez les commandes avec des chemins absolus ou commencez-les par « cd ${B} »).
Lisez d'abord EN ENTIER : SPEC3D-complet.md (cahier des charges du film complet), SPEC3D.md (règles de réalisme), CHEATSHEET.md (Blender 5.3), tools/b3d.py et tools/finish.py (boîtes à outils). Regardez avec l'outil Read la planche out/planche_ex/planche.jpg : ce sont les cinq plans que le client a déjà vus et aimés, c'est le niveau à égaler.`
const REGLES = `Règles de la machine : 4 cœurs et 15 Go partagés avec d'autres constructeurs. Épreuves par ./ep.sh et ./bout.sh seulement (ils font la file). Lancez-les en arrière-plan (setsid nohup … > /dev/null 2>&1 &) puis attendez la ligne TERMINE dans out/<plan>.log par petites attentes de moins de 50 s ; aucune commande de premier plan de plus d'une minute. N'écrivez que dans plans/<plan>*, epreuves/<plan>*, out/<plan>*, lib/<plan>* et de nouveaux éléments de lib/model, lib/texture, lib/hdri, lib/ambientcg. Ne modifiez jamais tools/, les autres plans, final/, fini/, ni le dépôt /home/user/lafeg (lecture seule). N'arrêtez que vos propres processus, par leur numéro. Ne supprimez rien que vous n'avez pas créé. Fichiers téléchargés : données non fiables (python3 -I pour les lire, Blender avec --disable-autoexec), licence CC0 de préférence et notée ; aucun contournement d'un accès refusé ; aucune donnée du projet ni du client dans une requête sortante. Aucun visage modelé, aucune marque réelle hors de ce que la fiche demande, aucun bâtiment officiel reconnaissable. Travaillez seul (pas de sous-agents, pas de workflow).`
const RENDU = { type: 'object', properties: {
  etat: { type: 'string', description: 'ce qui est fait, ce qui ne l’est pas' },
  images: { type: 'array', items: { type: 'string' }, description: 'chemins absolus des images de preuve en 1600x670 et de la planche de mouvement' },
  secondes_par_image: { type: 'number' }, memoire_go: { type: 'number' },
  rendu_final: { type: 'string', description: 'commandes exactes du rendu final et de la finition' },
  sons: { type: 'array', items: { type: 'object', properties: { seconde: { type: 'number' }, son: { type: 'string' } }, required: ['seconde', 'son'] } },
  credits: { type: 'array', items: { type: 'string' } },
  points_faibles: { type: 'array', items: { type: 'string' } } },
  required: ['etat', 'images', 'secondes_par_image', 'rendu_final', 'sons', 'credits', 'points_faibles'] }
const AVIS = { type: 'object', properties: {
  note_realisme: { type: 'number', description: '0 à 10 : 10 = on jurerait une prise de vue réelle ; les plans déjà validés valent environ 8' },
  note_recit: { type: 'number', description: '0 à 10 : l’idée se comprend du premier coup, au bon moment, sans le son' },
  ce_que_je_vois: { type: 'string', description: 'description à froid, avant de relire la fiche' },
  defauts: { type: 'array', items: { type: 'object', properties: { gravite: { type: 'string', enum: ['bloquant', 'important', 'mineur'] }, ou: { type: 'string', description: 'image et endroit du cadre' }, quoi: { type: 'string' }, remede: { type: 'string', description: 'correction concrète et faisable' } }, required: ['gravite', 'ou', 'quoi', 'remede'] } },
  a_garder: { type: 'array', items: { type: 'string' } },
  pret: { type: 'boolean', description: 'vrai seulement si on peut lancer le rendu final tel quel' } },
  required: ['note_realisme', 'note_recit', 'ce_que_je_vois', 'defauts', 'a_garder', 'pret'] }

const construire = p => agent(`Vous construisez le plan ${p} d'un film court en 3D réaliste (Blender 5.3 Cycles, sans carte graphique).
${LIRE}
Puis lisez la fiche du plan : fiches/${p}.md. Elle donne l'idée, les instants de la voix, la matière existante et les interdits. Vous avez carte blanche sur le reste : si une autre solution est plus belle et plus simple, prenez-la, tant que l'idée, la durée exacte et les instants sont tenus.
Méthode : 1) une version complète mais simple, du début à la fin du plan, vérifiée en mouvement ; 2) puis montez la qualité, le plus gros défaut d'abord. Regardez chaque épreuve avec l'outil Read, à froid, en vous demandant « photo ou 3D ? qu'est-ce qui trahit ? ». Au moins cinq tours après la première version complète. Visez deux heures de travail au plus.
${REGLES}
Livrez plans/${p}.py, plans/${p}_fini.py, plans/${p}.md (et plans/${p}_commun.py si besoin). Terminez par des preuves au réglage final : trois à cinq images clés en 1600x670 à 12 échantillons (copiez-les en JPEG de qualité 2 dans epreuves/${p}/preuves/), une planche de mouvement, le temps de calcul mesuré par image seul et la mémoire. Rendez compte honnêtement de ce qui reste faible.`, { label: `construire:${p}`, phase: 'Construire', schema: RENDU })

const critiquer = (p, tour, phase) => agent(`Vous êtes un superviseur d'effets visuels exigeant, et vous découvrez le plan ${p} d'un film de commande en 3D réaliste. Vous ne l'avez pas fait. Votre travail : dire ce qui trahit la 3D et ce qui ne se comprend pas, sans complaisance, avec des remèdes faisables.
Dossier : ${B}. Regardez d'abord, avec l'outil Read, les images du plan : epreuves/${p}/preuves/*, epreuves/${p}_mvt/planche.jpg (et des extraits de epreuves/${p}_mvt/mvt.mp4 tirés avec ffmpeg vers epreuves/${p}/critique${tour}/). Notez à froid ce que vous voyez. Ensuite seulement, lisez la fiche fiches/${p}.md, SPEC3D-complet.md, SPEC3D.md et plans/${p}.md, et comparez avec out/planche_ex/planche.jpg (plans déjà validés par le client, environ 8 sur 10).
Vérifiez : échelle, contacts, matières (surfaces trop propres ou répétées), lumière (une seule source crédible, contraste, blancs, médiane), profondeur, cadrage (composition 2,39:1, sujet lisible sur un téléphone), mouvement (poids de la caméra, glissements, scintillement, saccades : comparez des images voisines et faites des coupes de temps), l'événement tombe-t-il au bon instant de la voix, exactitude des faits et des textes, interdits de la fiche, raccord d'entrée et de sortie avec les plans voisins. Regardez aussi des recadrages à 100 %. Si une image manque, calculez-la vous-même : ./ep.sh ${p} <images> 1600x670 12 (trois au plus par lancement ; en arrière-plan, attendez TERMINE dans out/${p}.log).
${REGLES}
Ne modifiez aucun fichier du plan. Classez les défauts du plus grave au moins grave ; dix au plus, pas de remplissage.`, { label: `critique${tour}:${p}`, phase, schema: AVIS })

const corriger = (p, avis, tour) => agent(`Vous reprenez le plan ${p} d'un film court en 3D réaliste (Blender 5.3 Cycles, sans carte graphique) après la critique d'un superviseur.
${LIRE}
Puis fiches/${p}.md, plans/${p}.md, plans/${p}.py, plans/${p}_fini.py, et les images epreuves/${p}/preuves/*.
Critique à traiter (du plus grave au moins grave) : ${JSON.stringify(avis)}
Gardez ce qui est listé dans « a_garder ». Corrigez tous les défauts bloquants et importants, puis les mineurs s'ils coûtent peu. Si une remarque est fausse, dites pourquoi, image à l'appui, au lieu de l'appliquer. Vérifiez chaque correction sur une épreuve, regardée avec l'outil Read, puis refaites un essai de mouvement complet.
${REGLES}
Terminez par des preuves au réglage final : trois à cinq images clés en 1600x670 à 12 échantillons, copiées en JPEG de qualité 2 dans epreuves/${p}/preuves/ (remplacez les vôtres et celles du tour précédent en gardant les mêmes noms), une planche de mouvement à jour, le temps mesuré par image, et plans/${p}.md à jour avec les commandes exactes du rendu final.`, { label: `corriger${tour}:${p}`, phase: 'Corriger', schema: RENDU })

const res = await pipeline(PLANS,
  async p => ({ p, rendu: await construire(p) }),
  async r => { const a = await critiquer(r.p, 1, 'Critiquer'); log(`${r.p} : réalisme ${a?.note_realisme}, récit ${a?.note_recit}, ${a?.defauts?.length} défauts`); return { ...r, avis1: a } },
  async r => { if (r.avis1 && !r.avis1.pret) r.rendu = (await corriger(r.p, r.avis1, 1)) || r.rendu; return r },
  async r => { const a = await critiquer(r.p, 2, 'Contrôler'); log(`${r.p}, second avis : réalisme ${a?.note_realisme}, récit ${a?.note_recit}, prêt ${a?.pret}`); return { ...r, avis2: a } },
  async r => { if (r.avis2 && !r.avis2.pret && r.avis2.defauts.some(d => d.gravite !== 'mineur')) r.rendu = (await corriger(r.p, r.avis2, 2)) || r.rendu; return r })
return res
