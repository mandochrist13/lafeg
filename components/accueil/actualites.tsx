import Image from "next/image";
import Link from "next/link";

const lead = {
  href: "/activite/actualites/gabon-economic-forum-2026",
  title: "Gabon Economic Forum 2026",
  date: "27 juin 2026",
  place: "Palais des congrès, Libreville",
  text: "Une édition placée sous le thème « Des entreprises fortes pour une croissance durable et une prospérité partagées ».",
  image: "/images/accueil/gef-2026.webp",
  alt: "Affiche du Gabon Economic Forum 2026",
};

const news = [
  {
    href: "/activite/actualites/nomination-secretaire-generale",
    title: "Gina Eyama Ondo nommée au poste de Secrétaire Général",
    date: "Nomination",
    image: "/images/accueil/secretaire-generale.webp",
    alt: "Portrait de Gina Eyama Ondo",
    position: "object-[50%_10%]",
  },
  {
    href: "/activite/actualites/forum-libreville-2026",
    title: "Forum international de Libreville pour l’innovation et le développement",
    date: "3 mai 2026",
    image: "/images/accueil/forum-palais.webp",
    alt: "Le Palais des congrès de Libreville, de nuit",
    position: "object-center",
  },
  {
    href: "https://guide-numerique.lafeg.ga",
    title: "Un guide numérique pour accompagner les PME",
    date: "En ligne",
    image: "/images/accueil/guide-numerique-pme.webp",
    alt: "Une entrepreneure consulte le guide numérique des PME",
    position: "object-[50%_20%]",
  },
];

export default function Actualites() {
  return (
    <section className="bg-white py-16 lg:py-24">
      <div className="container mx-auto px-4">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <h2 className="titre">La FEG en action</h2>
          <Link href="/activite/actualites" className="lien">
            Toutes les actualités
          </Link>
        </div>

        <Link href={lead.href} className="group mt-10 grid items-center gap-8 lg:grid-cols-5 lg:gap-14">
          <Image
            src={lead.image}
            alt={lead.alt}
            width={1200}
            height={676}
            sizes="(min-width: 1024px) 60vw, 100vw"
            className="h-auto w-full rounded-xl lg:col-span-3"
          />
          <div className="lg:col-span-2">
            <p className="text-gray-600">
              {lead.date}, {lead.place}
            </p>
            <h3 className="mt-3 text-2xl font-bold leading-snug text-primary-950 group-hover:underline group-hover:decoration-bronze group-hover:underline-offset-4 lg:text-3xl">
              {lead.title}
            </h3>
            <p className="mt-4 text-lg leading-relaxed text-gray-700">{lead.text}</p>
          </div>
        </Link>

        <ul className="mt-14 grid gap-10 md:grid-cols-3 md:gap-8">
          {news.map((n) => (
            <li key={n.href}>
              <Link href={n.href} className="group block">
                <div className="relative aspect-[4/3] overflow-hidden rounded-xl bg-primary-950">
                  <Image src={n.image} alt={n.alt} fill sizes="(min-width: 768px) 33vw, 100vw" className={`object-cover ${n.position}`} />
                </div>
                <p className="mt-4 text-gray-600">{n.date}</p>
                <h3 className="mt-1 text-xl font-bold leading-snug text-primary-950 group-hover:underline group-hover:decoration-bronze group-hover:underline-offset-4">
                  {n.title}
                </h3>
              </Link>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
