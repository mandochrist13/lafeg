import Image from "next/image";
import Link from "next/link";
import Decale from "./decale";

const survol = "group-hover:underline group-hover:decoration-bronze group-hover:underline-offset-4";

const lead = {
  href: "/activite/actualites/gabon-economic-forum-2026",
  title: "Gabon Economic Forum 2026",
  text: "Une édition placée sous le thème « Des entreprises fortes pour une croissance durable et une prospérité partagées ».",
  image: "/images/accueil/gef-2026.webp",
  alt: "Affiche du Gabon Economic Forum 2026",
};

const news = [
  {
    href: "https://guide-numerique.lafeg.ga",
    title: "Un guide numérique pour accompagner les PME",
    text: "Textes juridiques et institutions financières, réunis en ligne.",
    image: "/images/accueil/guide-numerique-pme.webp",
    alt: "Une entrepreneure consulte le guide numérique des PME",
    position: "object-[50%_20%]",
  },
  {
    href: "/activite/actualites/forum-libreville-2026",
    title: "Forum international de Libreville",
    text: "Un rendez-vous consacré à l’innovation et au développement.",
    image: "/images/accueil/forum-palais.webp",
    alt: "Le Palais des congrès de Libreville, de nuit",
    position: "object-center",
  },
];

const agenda = [
  { day: "20-23", month: "sept. 2026", title: "SIFFP et Cuisine Bain Expo", place: "Palais des expositions, Alger", href: "https://www.siffp.com" },
  {
    day: "27",
    month: "juin 2026",
    title: "Gabon Economic Forum",
    place: "Palais des congrès, Libreville",
    href: "/activite/actualites/gabon-economic-forum-2026",
  },
  {
    day: "3",
    month: "mai 2026",
    title: "Forum international pour l’innovation et le développement",
    place: "Libreville",
    href: "/activite/actualites/forum-libreville-2026",
  },
];

export default function Actualites() {
  return (
    <section className="overflow-x-clip bg-white py-16 lg:py-24">
      <div className="container mx-auto px-4">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <h2 className="titre">Actualités</h2>
          <Link href="/activite/actualites" className="lien">
            Toutes les actualités
          </Link>
        </div>

        <div className="mt-10 grid gap-10 lg:grid-cols-12 lg:gap-12">
          <Link href={lead.href} className="group block lg:col-span-8">
            <Image
              src={lead.image}
              alt={lead.alt}
              width={1200}
              height={676}
              sizes="(min-width: 1024px) 66vw, 100vw"
              className="h-auto w-full rounded-2xl"
            />
            <Decale
              x={50}
              y={70}
              className="relative -mt-2 ml-8 rounded-xl bg-white p-6 shadow-[0_24px_48px_-16px_rgba(6,61,33,0.35)] sm:-mt-14 sm:ml-[38%] sm:p-8 lg:-mr-6"
            >
              <h3 className={`text-2xl font-bold leading-snug text-primary-950 lg:text-[1.75rem] ${survol}`}>{lead.title}</h3>
              <p className="mt-2 leading-relaxed text-gray-700">{lead.text}</p>
            </Decale>
          </Link>

          <div className="lg:col-span-4">
            <h3 className="text-2xl font-bold text-primary-950">Nos rendez-vous</h3>
            <ul className="mt-4 divide-y divide-gray-200 border-y border-gray-200">
              {agenda.map((e) => (
                <li key={e.title} className="flex gap-5 py-5">
                  <p className="flex h-20 w-24 shrink-0 flex-col items-center justify-center rounded-lg bg-olive-50 text-primary-950">
                    <span className="text-2xl font-bold leading-none">{e.day}</span>
                    <span className="mt-1.5 text-sm">{e.month}</span>
                  </p>
                  <div>
                    <h4 className="font-bold leading-snug text-primary-950">
                      {e.href ? (
                        <Link href={e.href} className="hover:underline hover:decoration-bronze hover:underline-offset-4">
                          {e.title}
                        </Link>
                      ) : (
                        e.title
                      )}
                    </h4>
                    <p className="mt-1 text-gray-600">{e.place}</p>
                  </div>
                </li>
              ))}
            </ul>
            <Link href="/activite/agenda" className="lien mt-6">
              Voir l’agenda
            </Link>
          </div>
        </div>

        <ul className="mt-14 grid gap-10 md:grid-cols-2 lg:mt-16 lg:gap-12">
          {news.map((n, i) => (
            <li key={n.href} className={i % 2 ? "md:translate-y-10" : ""}>
              <Link href={n.href} className="group flex items-center gap-5 sm:gap-7">
                <Decale
                  x={-36}
                  y={24}
                  className="relative h-32 w-32 shrink-0 overflow-hidden rounded-2xl sm:h-40 sm:w-52 md:h-36 md:w-36 lg:h-40 lg:w-52"
                >
                  <Image src={n.image} alt={n.alt} fill sizes="208px" className={`object-cover ${n.position}`} />
                </Decale>
                <div>
                  <h3 className={`text-lg font-bold leading-snug text-primary-950 lg:text-xl ${survol}`}>{n.title}</h3>
                  <p className="mt-2 leading-relaxed text-gray-700">{n.text}</p>
                </div>
              </Link>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
