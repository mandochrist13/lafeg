import Link from "next/link";
import PublicationCover3D from "@/components/publication-cover-3d";
import Decale from "./decale";

const publications = [
  {
    href: "/CHARTE_FEG.pdf",
    title: "Charte d’éthique et de déontologie",
    text: "Les valeurs et les règles de conduite partagées par tous les adhérents.",
    detail: "PDF, 12 pages",
    category: "Charte",
    mention: "2023",
  },
  {
    href: "/Services.pdf",
    title: "Les services offerts aux membres",
    text: "Publications, formation, dialogue public-privé, réseau d’affaires et médiation.",
    detail: "PDF, 1 page",
    category: "Services",
    mention: "Adhérents",
  },
  {
    href: "https://guide-numerique.lafeg.ga",
    title: "Guide numérique des PME",
    text: "Les textes juridiques et les institutions financières utiles aux PME.",
    detail: "Site internet",
    category: "Guide",
    mention: "PME",
  },
];

export default function Publications() {
  return (
    <section className="bg-olive-50 py-16 lg:py-24">
      <div className="container mx-auto px-4">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <h2 className="titre">Nos publications</h2>
          <Link href="/publications" className="lien">
            Toutes les publications
          </Link>
        </div>
        <ul className="mt-10 grid gap-10 md:grid-cols-3 md:gap-8">
          {publications.map((p, i) => (
            <li key={p.href}>
              <Decale y={30 + i * 55}>
                <a href={p.href} target="_blank" rel="noopener noreferrer" className="group block">
                  <div aria-hidden="true">
                    <PublicationCover3D title={p.title} category={p.category} date={p.mention} />
                  </div>
                  <h3 className="mt-6 text-xl font-bold leading-snug text-primary-950 group-hover:underline group-hover:decoration-bronze group-hover:underline-offset-4">
                    {p.title}
                  </h3>
                  <p className="mt-2 leading-relaxed text-gray-700">{p.text}</p>
                  <p className="mt-2 text-sm text-gray-600">{p.detail}</p>
                </a>
              </Decale>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
