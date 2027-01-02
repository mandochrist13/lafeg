import Link from "next/link";
import Image from "next/image";

const columns = [
  {
    title: "La FEG",
    links: [
      { href: "/la-feg?tab=a-propos", label: "À propos" },
      { href: "/la-feg?tab=presidence", label: "Le président" },
      { href: "/la-feg?tab=gouvernance", label: "La gouvernance" },
      { href: "/la-feg?tab=histoire", label: "Notre histoire" },
      { href: "/la-feg?tab=services", label: "Nos services" },
    ],
  },
  {
    title: "Activités",
    links: [
      { href: "/activite/actualites", label: "Actualités" },
      { href: "/activite/agenda", label: "Agenda" },
      { href: "/activite/communiques", label: "Communiqués" },
      { href: "/activite/evenements", label: "Événements" },
    ],
  },
  {
    title: "Ressources",
    links: [
      { href: "/documentation", label: "Documentation" },
      { href: "/presse-media", label: "Presse et médias" },
      { href: "/membre", label: "Nos membres" },
      { href: "/devenir-membre", label: "Adhérer" },
    ],
  },
];

const socials = [
  { href: "https://linkedin.com/company/feg", label: "LinkedIn" },
  { href: "https://facebook.com/feg", label: "Facebook" },
  { href: "https://twitter.com/feg", label: "X" },
  { href: "https://youtube.com/@feg", label: "YouTube" },
];

export default function Footer() {
  return (
    <footer className="bg-primary-950 text-white">
      <div className="mx-auto max-w-[1400px] px-6 lg:px-10">
        <div className="grid gap-x-10 gap-y-12 border-t border-white/20 py-14 lg:grid-cols-12 lg:py-20">
          <div className="lg:col-span-5">
            <Image src="/images/logo.png" alt="FEG, Fédération des Entreprises du Gabon" width={188} height={169} className="h-24 w-auto" />
            <address className="mt-8 not-italic leading-relaxed text-white/80">
              Immeuble Odyssée, boulevard de l’Indépendance
              <br />
              Libreville, Gabon
            </address>
            <p className="mt-4 flex flex-col items-start gap-1 text-lg font-medium">
              <a href="tel:+24111775595" className="lien-discret">
                +241 11 77 55 95
              </a>
              <a href="mailto:info@lafeg.ga" className="lien-discret">
                info@lafeg.ga
              </a>
            </p>
          </div>

          <div className="grid grid-cols-2 gap-10 sm:grid-cols-3 lg:col-span-7">
            {columns.map((c) => (
              <div key={c.title}>
                <h2 className="text-base font-bold text-bronze-light">{c.title}</h2>
                <ul className="mt-3 space-y-1">
                  {c.links.map((l) => (
                    <li key={l.href}>
                      <Link href={l.href} className="lien-discret inline-block py-1 text-white/85">
                        {l.label}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        <div className="flex flex-col gap-5 border-t border-white/20 py-7 text-sm text-white/75 md:flex-row md:items-center md:justify-between">
          <p>
            © {new Date().getFullYear()} Fédération des Entreprises du Gabon. Site réalisé par{" "}
            <a href="https://cof13.com" target="_blank" rel="noopener noreferrer" className="lien-discret text-white">
              COF13
            </a>
          </p>
          <ul className="flex flex-wrap gap-x-6 gap-y-2">
            {socials.map((s) => (
              <li key={s.label}>
                <a href={s.href} target="_blank" rel="noopener noreferrer" className="lien-discret">
                  {s.label}
                </a>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </footer>
  );
}
