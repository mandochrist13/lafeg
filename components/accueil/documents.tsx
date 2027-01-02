import Image from "next/image";
import Link from "next/link";

const documents = [
  {
    href: "https://guide-numerique.lafeg.ga",
    title: "Guide numérique des PME",
    detail: "Site dédié",
    image: "/images/accueil/guide-numerique-pme.webp",
    alt: "Une entrepreneure consulte le guide numérique des PME sur son ordinateur",
  },
  {
    href: "/CHARTE_FEG.pdf",
    title: "Charte d’éthique et de déontologie",
    detail: "PDF, 12 pages",
    image: "/images/accueil/couv-charte.webp",
    alt: "Couverture de la charte d’éthique et de déontologie",
  },
  {
    href: "/Services.pdf",
    title: "Services offerts aux membres",
    detail: "PDF, 1 page",
    image: "/images/accueil/couv-services.webp",
    alt: "Première page du document des services offerts aux membres",
  },
];

export default function DocumentsAccueil() {
  return (
    <section className="overflow-hidden bg-olive-100 py-20 text-primary-950 lg:py-28">
      <div className="mx-auto max-w-[1400px] px-6 lg:px-10">
        <div className="flex flex-wrap items-end justify-between gap-x-10 gap-y-4">
          <h2 className="titre">À consulter</h2>
          <Link href="/documentation" className="lien">
            Toute la documentation
          </Link>
        </div>

        <ul className="mt-10 grid gap-10 sm:grid-cols-3 sm:gap-6 lg:mt-14 lg:gap-10">
          {documents.map((d) => (
            <li key={d.href}>
              <a href={d.href} target="_blank" rel="noopener noreferrer" className="group block">
                {/* Le document sort de sa pochette au survol. */}
                <div className="relative h-72 overflow-hidden bg-primary-950 lg:h-96">
                  <div className="absolute inset-x-[16%] bottom-0 top-12 translate-y-6 shadow-[0_-8px_40px_rgba(0,0,0,0.35)] transition-transform duration-700 ease-sortie group-hover:translate-y-0 group-focus-visible:translate-y-0 lg:top-14">
                    <Image src={d.image} alt={d.alt} fill sizes="(min-width: 640px) 25vw, 70vw" className="object-cover object-top" />
                  </div>
                </div>
                <h3 className="mt-5 font-hyundai-head text-xl font-medium leading-snug lg:text-2xl">
                  <span className="souligne">{d.title}</span>
                </h3>
                <p className="mt-1 text-primary-950/75">{d.detail}</p>
              </a>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
