// Fiche de brief : une page A4 à remplir. usage : node fiche.js sortie.docx
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, AlignmentType, VerticalAlign, HeightRule } = require('docx');
const F = 'Calibri', INK = '1F2430', BLEU = '0B3C6F', OR = 'B8862B', GRIS = '5B6472';
const W = [2900, 3100, 4200], T = W.reduce((a, b) => a + b);
const typo = t => t.replace(/ ([?!:;»])/g, '\u00A0$1').replace(/« /g, '«\u00A0').replace('passe-t-il', 'passe\u2011t\u2011il').replace('sous-titres', 'sous\u2011titres').replace(/'/g, '\u2019');
const R = (t, o = {}) => new TextRun({ text: typo(t), font: F, size: 21, color: INK, ...o });
const P = (runs, o = {}) => new Paragraph({ spacing: { before: 0, after: 0 }, children: [].concat(runs), ...o });
const fin = { style: BorderStyle.SINGLE, size: 4, color: 'C9CED6' }, non = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const cell = (i, ch, o = {}) => new TableCell({ width: { size: W[i], type: WidthType.DXA }, margins: { top: 60, bottom: 60, left: 110, right: 110 }, verticalAlign: VerticalAlign.CENTER, borders: { top: fin, bottom: fin, left: i === 2 ? fin : non, right: i === 2 ? fin : non }, children: ch, ...o });
const VIDEO = [
  ["Le but", "Que doit-on retenir ou faire après la vidéo ?", "Retenir un nom et le visage qui va avec."],
  ["Le public et l'usage", "Qui regarde, où, sur quel écran ?", "Les adhérents, sur téléphone, souvent sans le son."],
  ["Les mots exacts", "Noms, titres, textes à dire ou à afficher ?", "« Alain-Claude Kouakoua, Président de la FEG ». Voix off déjà enregistrée."],
  ["Le son", "Voix, musique, bruits, sous-titres ?", "Une voix d'homme, une musique grave, le vent. Sous-titres."],
  ["Les interdits", "Visages, marques, sujets à éviter ?", "Pas de visage recréé en 3D : la photo officielle seulement."],
  ["Le cadre", "Durée, format, date de livraison ? Qui valide ?", "25 secondes, horizontal, pour vendredi. Une seule personne valide."],
];
const PLAN = [
  ["L'idée en une phrase", "Qui ou quoi, où, que se passe-t-il ?", "À l'aube, au-dessus de la forêt, le premier rayon de soleil descend sur une forteresse."],
  ["La caméra", "Drone, gros plan, hauteur d'homme ? Fixe ou mobile ?", "Vue de drone qui avance lentement."],
  ["La lumière", "Quelle heure, quel temps ?", "Aube, brume dans la vallée, soleil bas à gauche."],
  ["Les matières", "Neuf ou usé, mouillé, poussiéreux ?", "Vieille pierre, coulures noires, lierre."],
  ["Le moment fort", "Quelle action, sur quel mot ? Première et dernière image ?", "La lumière atteint le mur sur le mot « imprenables ». On ouvre dans l'ombre, on finit en plein soleil."],
];
const tete = new TableRow({ tableHeader: true, children: ["La question", "Exemple", "Votre réponse"].map((t, i) => cell(i, [P(R(t, { bold: true, color: 'FFFFFF' }))], { shading: { type: ShadingType.CLEAR, fill: BLEU, color: 'auto' }, borders: { top: non, bottom: non, left: non, right: non } })) });
const bande = (a, b) => new TableRow({ cantSplit: true, children: [new TableCell({ columnSpan: 3, width: { size: T, type: WidthType.DXA }, margins: { top: 50, bottom: 50, left: 110, right: 110 }, shading: { type: ShadingType.CLEAR, fill: 'E9EEF5', color: 'auto' }, borders: { top: non, bottom: non, left: non, right: non }, children: [P([R(a, { bold: true, color: BLEU, size: 23 }), R(b, { color: GRIS, size: 21 })], { keepNext: true })] })] });
let n = 0;
const ligne = ([q, d, e]) => new TableRow({ cantSplit: true, height: { value: 880, rule: HeightRule.ATLEAST }, children: [
  cell(0, [P([R(`${++n}. ${q}`, { bold: true, color: BLEU, size: 23 })]), P(R(d, { color: GRIS, size: 20 }))]),
  cell(1, [P(R(e, { italics: true }))]), cell(2, [P(R(''))])] });
const rows = [bande("La vidéo", "  à remplir une seule fois"), ...VIDEO.map(ligne), bande("Chaque plan", "  à répéter pour chaque image importante (exemple : la forteresse)"), ...PLAN.map(ligne)];
const doc = new Document({ creator: 'FEG', title: 'Fiche de brief : vidéo 3D réaliste', description: 'Onze questions avant une vidéo 3D',
  styles: { default: { document: { run: { font: F, size: 21 } }, title: { run: { font: F, size: 40, bold: true, color: BLEU }, paragraph: { spacing: { before: 0, after: 60 }, keepNext: true } } } },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1000, bottom: 900, left: 853, right: 853 } } }, children: [
    new Paragraph({ style: 'Title', children: [new TextRun({ text: typo('Fiche de brief : vidéo 3D réaliste') })] }),
    P([R("Remplissez ce que vous savez ; pour une case vide, je vous fais une proposition. Vous pouvez aussi répondre dans un message, en suivant les numéros.", { size: 22 })], { spacing: { before: 0, after: 140 } }),
    new Table({ width: { size: T, type: WidthType.DXA }, columnWidths: W, rows: [tete, ...rows] }),
    P([R("À joindre : ", { bold: true, color: OR }), R("les photos et logos officiels, et deux ou trois images de référence. Pour une vidéo d'inspiration, envoyez le fichier, ou des captures en notant la minute et la seconde : je ne peux pas ouvrir les liens YouTube.")], { spacing: { before: 150, after: 0 } }),
    P([R("Ensuite : ", { bold: true, color: OR }), R("je vous montre une image fixe par plan. Vous validez ou vous corrigez, puis je calcule le film. Après cette étape, un changement oblige à refaire tout le plan.")], { spacing: { before: 80, after: 0 } }),
  ] }] });
Packer.toBuffer(doc).then(b => fs.writeFileSync(process.argv[2], b));
