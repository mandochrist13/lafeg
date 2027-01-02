import Link from "next/link";
import Image from "next/image";
import { Mail, MapPin, Phone } from "lucide-react";

const columns = [
  {
    title: "La FEG",
    links: [
      { href: "/la-feg?tab=a-propos", label: "À propos de nous" },
      { href: "/la-feg?tab=presidence", label: "Le président" },
      { href: "/la-feg?tab=gouvernance", label: "La gouvernance" },
      { href: "/la-feg?tab=histoire", label: "Notre histoire" },
      { href: "/la-feg?tab=services", label: "Nos services" },
    ],
  },
  {
    title: "Nos activités",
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
  {
    href: "https://facebook.com/feg",
    label: "Facebook",
    icon: "M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z",
  },
  {
    href: "https://linkedin.com/company/feg",
    label: "LinkedIn",
    icon: "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z",
  },
  {
    href: "https://twitter.com/feg",
    label: "X",
    icon: "M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z",
  },
  {
    href: "https://youtube.com/@feg",
    label: "YouTube",
    icon: "M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z",
  },
];

const lien = "text-white/85 transition-colors duration-200 hover:text-bronze-light";

export default function Footer() {
  return (
    <footer className="bg-primary-950 text-white">
      <div className="container mx-auto px-4">
        <div className="grid gap-12 py-14 lg:grid-cols-12 lg:py-16">
          <div className="lg:col-span-5">
            <Image src="/images/logo.png" alt="FEG, Fédération des Entreprises du Gabon" width={188} height={169} className="h-20 w-auto" />
            <p className="mt-5">La voix du secteur privé gabonais depuis 1959.</p>
            <ul className="mt-5 space-y-3 text-white/85">
              <li className="flex gap-3">
                <MapPin aria-hidden="true" size={20} className="mt-0.5 shrink-0 text-bronze" />
                Immeuble Odyssée, boulevard de l’Indépendance, Libreville
              </li>
              <li>
                <a href="tel:+24111775595" className={`flex gap-3 ${lien}`}>
                  <Phone aria-hidden="true" size={20} className="mt-0.5 shrink-0 text-bronze" />
                  +241 11 77 55 95
                </a>
              </li>
              <li>
                <a href="mailto:info@lafeg.ga" className={`flex gap-3 ${lien}`}>
                  <Mail aria-hidden="true" size={20} className="mt-0.5 shrink-0 text-bronze" />
                  info@lafeg.ga
                </a>
              </li>
            </ul>
          </div>

          <div className="grid grid-cols-2 gap-10 sm:grid-cols-3 lg:col-span-7">
            {columns.map((c) => (
              <div key={c.title}>
                <h2 className="font-bold text-bronze-light">{c.title}</h2>
                <ul className="mt-3 space-y-1">
                  {c.links.map((l) => (
                    <li key={l.href}>
                      <Link href={l.href} className={`inline-block py-1 ${lien}`}>
                        {l.label}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        <div className="flex flex-col gap-5 border-t border-white/20 py-6 text-sm text-white/80 sm:flex-row sm:items-center sm:justify-between">
          <p>
            © {new Date().getFullYear()} Fédération des Entreprises du Gabon. Site réalisé par{" "}
            <a href="https://cof13.com" target="_blank" rel="noopener noreferrer" className="font-bold text-bronze-light hover:underline">
              COF13
            </a>
          </p>
          <ul className="flex gap-2">
            {socials.map((s) => (
              <li key={s.label}>
                <a
                  href={s.href}
                  target="_blank"
                  rel="noopener noreferrer"
                  aria-label={s.label}
                  className="flex h-10 w-10 items-center justify-center rounded-lg text-white/85 transition-colors duration-200 hover:bg-white/10 hover:text-white"
                >
                  <svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor" className="h-5 w-5">
                    <path d={s.icon} />
                  </svg>
                </a>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </footer>
  );
}
