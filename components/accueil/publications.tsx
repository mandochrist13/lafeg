import Image from "next/image";
import Link from "next/link";

const publications = [
  {
    href: "/CHARTE_FEG.pdf",
    title: "Charte d’éthique et de déontologie",
    text: "Les valeurs et les règles de conduite partagées par tous les adhérents.",
    detail: "PDF, 12 pages",
    image: "/images/accueil/couv-charte.webp",
  },
  {
    href: "/Services.pdf",
    title: "Les services offerts aux membres",
    text: "Publications, formation, dialogue public-privé, réseau d’affaires et médiation.",
    detail: "PDF, 1 page",
    image: "/images/accueil/couv-services.webp",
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
        <ul className="mt-10 grid gap-8 lg:grid-cols-2">
          {publications.map((p) => (
            <li key={p.href}>
              <a
                href={p.href}
                target="_blank"
                rel="noopener noreferrer"
                className="group flex h-full items-center gap-6 rounded-xl bg-white p-5 sm:gap-8 sm:p-7"
              >
                <Image
                  src={p.image}
                  alt=""
                  width={320}
                  height={440}
                  className="h-40 w-[7.25rem] shrink-0 border border-gray-200 object-cover object-top sm:h-52 sm:w-[9.5rem]"
                />
                <div>
                  <h3 className="text-xl font-bold leading-snug text-primary-950 group-hover:underline group-hover:decoration-bronze group-hover:underline-offset-4">
                    {p.title}
                  </h3>
                  <p className="mt-2 leading-relaxed text-gray-700">{p.text}</p>
                  <p className="mt-3 text-sm text-gray-600">{p.detail}</p>
                </div>
              </a>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
