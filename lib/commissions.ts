export interface Commission {
  id: number;
  name: string;
  role: string;
  /** Absent tant que la FEG n'a pas fourni de portrait. */
  image?: string;
}

/** Commissions permanentes, affichées sur l'accueil et sur la page Gouvernance. */
export const commissions: Commission[] = [
  { id: 1, name: "Serge Dimitri MBA BEKALE", role: "Juridique et Fiscale", image: "/images/membres/mba-bekale.jpg" },
  { id: 2, name: "Benito NDONGO", role: "Gouvernance des Entreprises" },
  { id: 3, name: "Jean-Pierre BOZEC", role: "Éthique et Déontologie des Affaires" },
  { id: 4, name: "Murielle Natacha M'BOUNA", role: "Économie et Compétitivité", image: "/images/membres/mbouna.jpg" },
  { id: 5, name: "Jean Marie NTOUTOUME", role: "Transition Écologique" },
  { id: 6, name: "Claude AKOULOU EYELEKO", role: "Éducation, Formation et Compétence", image: "/images/membres/akoulou.jpg" },
  { id: 7, name: "Ismaël NDIAYE", role: "Relations Internationales", image: "/images/membres/ndiaye.jpg" },
  { id: 8, name: "Stéphane MOUSSIROU", role: "Santé et Prévoyance Sociale", image: "/images/membres/moussirou.jpg" },
  { id: 9, name: "Yannick EBEBIE", role: "Création d’Entreprises", image: "/images/membres/ebebie.jpg" },
];
