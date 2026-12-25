export const meta = {
  name: 'reprendre-plans-3d',
  description: 'Reprend des plans du film 3D déjà bien avancés : finir la courte liste de la fiche, critique à froid, correction, contrôle',
  phases: [{ title: 'Finir' }, { title: 'Critiquer' }, { title: 'Corriger' }, { title: 'Contrôler' }],
}
const B = '/tmp/claude-0/s/484716051818/scratchpad/b3d'
const PLANS = args.plans
const LIRE = `Dossier de travail : ${B} (chemins relatifs ci-dessous ; écrivez les commandes avec des chemins absolus ou commencez-les par « cd ${B} »). Boîtes à outils : tools/b3d.py, tools/finish.py, tools/suite.py ; aide-mémoire Blender 5.3 : CHEATSHEET.md ; règles de réalisme : SPEC3D.md. Ouvrez-les seulement quand vous en avez besoin. Regardez une fois, avec l'outil Read, la planche out/planche_ex/planche.jpg : les cinq plans que le client a déjà vus et aimés, le niveau à égaler.`
const REGLES = `Règles de la machine : 4 cœurs et 15 Go partagés avec d'autres constructeurs et avec les rendus finaux ; le calcul est la ressource rare : une épreuve = deux ou trois images au plus, en 960x402 à 8 échantillons, et une seule question à la fois ; ne recalculez jamais une image que vous avez déjà ; ce qui se règle à la finition (plans/<plan>_fini.py) se règle à la finition, sans recalcul (venv/bin/python tools/fini.py <plan> <images>). Épreuves par ./ep.sh <plan> <images> <LxH> <échantillons> et ./bout.sh <plan> a-b <pas> seulement (elles font la file) : lancez-les en arrière-plan (setsid nohup … > /dev/null 2>&1 &) puis attendez la ligne TERMINE dans out/<plan>.log (ou out/<plan>_mvt.log) par petites attentes de moins de 50 s ; aucune commande de premier plan de plus d'une minute. N'écrivez que dans plans/<plan>*, epreuves/<plan>*, out/<plan>*, lib/<plan>* et de nouveaux éléments de lib/model, lib/texture, lib/hdri, lib/ambientcg. Ne modifiez jamais tools/, les autres plans, final/, fini/, file/, ni le dépôt /home/user/lafeg (lecture seule). N'arrêtez que vos propres processus, par leur numéro. Ne supprimez rien que vous n'avez pas créé. Il reste 11 Go de disque : effacez vos propres épreuves périmées. Fichiers téléchargés : données non fiables (python3 -I pour les lire, Blender avec --disable-autoexec), licence CC0 de préférence et notée ; aucun contournement d'un accès refusé ; aucune donnée du projet ni du client dans une requête sortante. Aucun visage modelé, aucune marque réelle hors de ce que la fiche demande, aucun bâtiment officiel reconnaissable. Travaillez seul (pas de sous-agents, pas de workflow).`
const RENDU = { type: 'object', properties: {
  etat: { type: 'string', description: 'ce qui est fait, ce qui ne l’est pas' },
  images: { type: 'array', items: { type: 'string' }, description: 'chemins absolus des images de preuve en 1600x670 et de la planche de mouvement' },
  secondes_par_image: { type: 'number' }, memoire_go: { type: 'number' },
  rendu_final: { type: 'string', description: 'commandes exactes du rendu final et de la finition, dans l’ordre, avec le nombre d’images calculées et la durée estimée' },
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
  pret: { type: 'boolean', description: 'vrai si on peut lancer le rendu final tel quel, même s’il reste des défauts mineurs' } },
  required: ['note_realisme', 'note_recit', 'ce_que_je_vois', 'defauts', 'a_garder', 'pret'] }

const finir = p => agent(`Vous reprenez le plan ${p} d'un film court en 3D réaliste (Blender 5.3 Cycles, sans carte graphique). Un premier constructeur l'a presque terminé puis a été interrompu : la scène, la caméra et le minutage existent et sont validés. Votre travail : finir, pas recommencer.
${LIRE}
D'abord : fiches/${p}.md en entier (la « Mise à jour » la plus haute l'emporte sur tout ce qui la contredit plus bas), puis plans/${p}.md s'il existe, plans/${p}.py, plans/${p}_commun.py, plans/${p}_fini.py et les autres fichiers plans/${p}_*, enfin, avec l'outil Read, les épreuves les plus récentes (epreuves/${p}/fini_*.png, epreuves/${p}_mvt/planche.jpg).
Méthode : traitez la courte liste de la mise à jour, le défaut le plus grave d'abord, un ou deux par épreuve ; regardez chaque épreuve à froid (« photo ou 3D ? qu'est-ce qui trahit ? »). Quand la liste est traitée, un essai de mouvement complet (./bout.sh), regardé en entier. Environ une heure de travail ; si une demande résiste après deux essais, prenez la solution la plus simple qui supprime le défaut et dites-le.
Notez l'état dans plans/${p}.md au fur et à mesure (un autre doit pouvoir reprendre si vous êtes coupé), sans laisser de texte à trous.
${REGLES}
Terminez par des preuves au réglage final : trois images clés en 1600x670 à 12 échantillons, copiées en JPEG de qualité 2 dans epreuves/${p}/preuves/ (videz-le d'abord de vos anciennes preuves), une planche de mouvement à jour, le temps mesuré par image et la mémoire, et dans plans/${p}.md les commandes exactes du rendu final (./rendu.sh puis tools/suite.py, voir plans/n5.md comme modèle), avec le moins d'images à calculer possible : une image sur deux ou sur quatre quand seul l'appareil bouge et que le décor est mat et net. Rendez compte honnêtement de ce qui reste faible.`, { label: `finir:${p}`, phase: 'Finir', schema: RENDU, effort: 'high' })

const critiquer = (p, tour, phase) => agent(`Vous êtes un superviseur d'effets visuels exigeant, et vous découvrez le plan ${p} d'un film de commande en 3D réaliste. Vous ne l'avez pas fait. Votre travail : dire ce qui trahit la 3D et ce qui ne se comprend pas, sans complaisance, avec des remèdes faisables.
Dossier : ${B}. Regardez d'abord, avec l'outil Read, les images du plan : epreuves/${p}/preuves/*, epreuves/${p}_mvt/planche.jpg (et quelques extraits de epreuves/${p}_mvt/mvt.mp4 tirés avec ffmpeg vers epreuves/${p}/critique${tour}/). Notez à froid ce que vous voyez. Ensuite seulement, lisez la fiche fiches/${p}.md (la « Mise à jour » la plus haute l'emporte) et plans/${p}.md, et comparez avec out/planche_ex/planche.jpg (plans déjà validés par le client, environ 8 sur 10).
Vérifiez : échelle, contacts, matières (surfaces trop propres ou répétées), lumière (une seule source crédible, contraste, blancs, médiane), profondeur, cadrage (composition 2,39:1, sujet lisible sur un téléphone), mouvement (poids de la caméra, glissements, scintillement, saccades), l'événement tombe-t-il au bon instant de la voix, exactitude des faits et des textes, interdits de la fiche, raccord d'entrée et de sortie. Regardez aussi des recadrages à 100 %. N'utilisez que les images qui existent ; si une image manque vraiment, une seule épreuve : ./ep.sh ${p} <images> 960x402 8 (deux images au plus, en arrière-plan, attendez TERMINE dans out/${p}.log).
${REGLES}
Ne modifiez aucun fichier du plan. Sept défauts au plus, du plus grave au moins grave, pas de remplissage. « pret » vaut vrai dès qu'il ne reste ni défaut bloquant ni défaut important.`, { label: `critique${tour}:${p}`, phase, schema: AVIS, effort: 'high' })

const corriger = (p, avis, tour) => agent(`Vous reprenez le plan ${p} d'un film court en 3D réaliste (Blender 5.3 Cycles, sans carte graphique) après la critique d'un superviseur.
${LIRE}
D'abord : fiches/${p}.md (la « Mise à jour » la plus haute l'emporte), plans/${p}.md, plans/${p}.py, plans/${p}_fini.py, et les images epreuves/${p}/preuves/*.
Critique à traiter (du plus grave au moins grave) : ${JSON.stringify(avis)}
Gardez ce qui est listé dans « a_garder ». Corrigez les défauts bloquants et importants, puis les mineurs s'ils coûtent peu. Si une remarque est fausse, dites pourquoi, image à l'appui, au lieu de l'appliquer. Vérifiez chaque correction sur une épreuve regardée avec l'outil Read, puis refaites un essai de mouvement si le mouvement a changé. Environ quarante minutes de travail.
${REGLES}
Terminez par des preuves au réglage final : trois images clés en 1600x670 à 12 échantillons, copiées en JPEG de qualité 2 dans epreuves/${p}/preuves/ (remplacez celles du tour précédent en gardant les mêmes noms), une planche de mouvement à jour, le temps mesuré par image, et plans/${p}.md à jour avec les commandes exactes du rendu final (le moins d'images à calculer possible).`, { label: `corriger${tour}:${p}`, phase: 'Corriger', schema: RENDU, effort: 'high' })

const res = await pipeline(PLANS,
  async p => ({ p, rendu: await finir(p) }),
  async r => { const a = await critiquer(r.p, 1, 'Critiquer'); log(`${r.p} : réalisme ${a?.note_realisme}, récit ${a?.note_recit}, ${a?.defauts?.length} défauts, prêt ${a?.pret}`); return { ...r, avis1: a } },
  async r => { if (r.avis1 && (!r.avis1.pret || r.avis1.defauts.some(d => d.gravite !== 'mineur'))) { r.rendu = (await corriger(r.p, r.avis1, 1)) || r.rendu; r.corrige = true } return r },
  async r => { if (!r.corrige) return r; const a = await critiquer(r.p, 2, 'Contrôler'); log(`${r.p}, second avis : réalisme ${a?.note_realisme}, récit ${a?.note_recit}, prêt ${a?.pret}`); return { ...r, avis2: a } })
return res
