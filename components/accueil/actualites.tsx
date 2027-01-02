import Image from "next/image";
import Link from "next/link";

const lead = {
  href: "/activite/actualites/gabon-economic-forum-2026",
  title: "Gabon Economic Forum : des entreprises fortes pour une croissance durable",
  date: "27 juin 2026",
  text: "Au Palais des congrès de Libreville, sur le thème de la croissance durable et de la prospérité partagée.",
  image: "/images/accueil/gef-2026.webp",
  alt: "Affiche du Gabon Economic Forum 2026",
};

const news = [
  {
    href: "/activite/actualites/nomination-secretaire-generale",
    title: "Gina Eyama Ondo nommée au poste de Secrétaire Général",
    date: null,
    image: "/images/accueil/secretaire-generale.webp",
    alt: "Portrait de Gina Eyama Ondo",
    position: "object-[50%_12%]",
  },
  {
    href: "/activite/actualites/forum-libreville-2026",
    title: "Forum international de Libreville pour l’innovation et le développement",
    date: "3 mai 2026",
    image: "/images/accueil/forum-palais.webp",
    alt: "Le Palais des congrès de Libreville, de nuit",
  },
  {
    href: "/activite/actualites/appel-manifestation-interet",
    title: "Appel à manifestation d’intérêt pour des projets innovants",
    date: "28 mars 2025",
    image: "/images/accueil/appel-manifestation.webp",
    alt: "Visuel de l’appel à manifestation d’intérêt",
  },
];

export default function ActualitesAccueil() {
  return (
    <section className="bg-white pb-20 lg:pb-36">
      <div className="mx-auto max-w-[1400px] px-6 lg:px-10">
        <div className="flex flex-wrap items-end justify-between gap-x-10 gap-y-4">
          <h2 className="titre text-primary-950">Actualités</h2>
          <Link href="/activite/actualites" className="lien text-primary-950">
            Toutes les actualités
          </Link>
        </div>

        <div className="mt-10 grid gap-12 lg:mt-14 lg:grid-cols-12 lg:gap-10">
          <Link href={lead.href} className="group block lg:col-span-7">
            <div className="overflow-hidden bg-olive-100">
              <Image
                src={lead.image}
                alt={lead.alt}
                width={1200}
                height={676}
                sizes="(min-width: 1024px) 58vw, 100vw"
                className="h-auto w-full transition-transform duration-700 ease-sortie group-hover:scale-[1.03]"
              />
            </div>
            <p className="mt-6 text-neutral-500">{lead.date}</p>
            <h3 className="mt-2 max-w-[28ch] font-hyundai-head text-2xl font-medium leading-tight tracking-[-0.015em] text-primary-950 lg:text-[2.125rem]">
              <span className="souligne">{lead.title}</span>
            </h3>
            <p className="mt-4 max-w-[58ch] leading-relaxed text-neutral-700 lg:text-lg">{lead.text}</p>
          </Link>

          <ul className="flex flex-col gap-8 lg:col-span-5 lg:gap-10">
            {news.map((n) => (
              <li key={n.href}>
                <Link href={n.href} className="group grid grid-cols-[112px_1fr] items-start gap-5 lg:grid-cols-[168px_1fr] lg:gap-7">
                  <div className="relative aspect-square overflow-hidden bg-olive-100">
                    <Image
                      src={n.image}
                      alt={n.alt}
                      fill
                      sizes="168px"
                      className={`object-cover transition-transform duration-700 ease-sortie group-hover:scale-105 ${n.position ?? ""}`}
                    />
                  </div>
                  <div>
                    {n.date && <p className="mb-1 text-neutral-500">{n.date}</p>}
                    <h3 className="font-hyundai-head text-lg font-medium leading-snug text-primary-950 lg:text-[1.375rem]">
                      <span className="souligne">{n.title}</span>
                    </h3>
                  </div>
                </Link>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
