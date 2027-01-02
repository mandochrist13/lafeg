"use client";

import Link from "next/link";
import Image from "next/image";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { ChevronDown, Mail, MapPin, Menu, Phone, X } from "lucide-react";

interface NavItem {
  label: string;
  /** Préfixes d'URL pour lesquels la rubrique est marquée comme active. */
  match: string[];
  href?: string;
  children?: { label: string; href: string }[];
}

const nav: NavItem[] = [
  { label: "Accueil", match: [], href: "/" },
  {
    label: "La FEG",
    match: ["/la-feg"],
    children: [
      { label: "À propos de nous", href: "/la-feg?tab=a-propos" },
      { label: "Le président", href: "/la-feg?tab=presidence" },
      { label: "La gouvernance", href: "/la-feg?tab=gouvernance" },
      { label: "Notre histoire", href: "/la-feg?tab=histoire" },
      { label: "Nos valeurs", href: "/la-feg?tab=valeurs" },
      { label: "Notre mission", href: "/la-feg?tab=mission" },
      { label: "Nos services", href: "/la-feg?tab=services" },
    ],
  },
  { label: "Nos membres", match: ["/membre"], href: "/membre" },
  {
    label: "Nos activités",
    match: ["/activite"],
    children: [
      { label: "Actualités", href: "/activite/actualites" },
      { label: "Agenda", href: "/activite/agenda" },
      { label: "Communiqués", href: "/activite/communiques" },
      { label: "Événements", href: "/activite/evenements" },
    ],
  },
  {
    label: "Nos publications",
    match: ["/documentation", "/presse-media", "/publications"],
    children: [
      { label: "Documentation", href: "/documentation" },
      { label: "Publications", href: "/publications" },
      { label: "Presse et médias", href: "/presse-media" },
    ],
  },
  { label: "Contact", match: ["/contact"], href: "/contact" },
];

export default function Header() {
  const pathname = usePathname() ?? "/";
  const [openMenu, setOpenMenu] = useState<string | null>(null);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [mobileSection, setMobileSection] = useState<string | null>(null);
  const navRef = useRef<HTMLElement>(null);

  useEffect(() => {
    setOpenMenu(null);
    setMobileOpen(false);
  }, [pathname]);

  useEffect(() => {
    document.documentElement.style.overflow = mobileOpen ? "hidden" : "";
    return () => {
      document.documentElement.style.overflow = "";
    };
  }, [mobileOpen]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setOpenMenu(null);
        setMobileOpen(false);
      }
    };
    const onPress = (e: PointerEvent) => {
      if (!navRef.current?.contains(e.target as Node)) setOpenMenu(null);
    };
    window.addEventListener("keydown", onKey);
    window.addEventListener("pointerdown", onPress);
    return () => {
      window.removeEventListener("keydown", onKey);
      window.removeEventListener("pointerdown", onPress);
    };
  }, []);

  const isActive = (item: NavItem) => (item.href === "/" ? pathname === "/" : item.match.some((m) => pathname.startsWith(m)));
  const itemClass = (item: NavItem) =>
    `flex items-center gap-1 rounded-lg px-3.5 py-2 text-[15px] font-medium transition-colors duration-200 ${
      isActive(item) ? "bg-primary-950 text-white" : "text-gray-800 hover:bg-olive-50 hover:text-primary-950"
    }`;

  return (
    <>
      <a
        href="#contenu"
        className="fixed left-4 top-3 z-[60] -translate-y-20 rounded-lg bg-white px-4 py-2 text-primary-950 focus:translate-y-0"
      >
        Aller au contenu
      </a>

      <div className="hidden bg-primary-950 text-sm text-white/90 lg:block">
        <div className="container mx-auto flex h-10 items-center gap-8 px-4">
          <a href="tel:+24111775595" className="flex items-center gap-2 hover:text-white hover:underline">
            <Phone aria-hidden="true" size={15} className="text-bronze" />
            +241 11 77 55 95
          </a>
          <a href="mailto:info@lafeg.ga" className="flex items-center gap-2 hover:text-white hover:underline">
            <Mail aria-hidden="true" size={15} className="text-bronze" />
            info@lafeg.ga
          </a>
          <p className="ml-auto flex items-center gap-2">
            <MapPin aria-hidden="true" size={15} className="text-bronze" />
            Immeuble Odyssée, boulevard de l’Indépendance, Libreville
          </p>
        </div>
      </div>

      <header className="sticky top-0 z-50 border-b border-gray-200 bg-white">
        <div className="container mx-auto flex h-20 items-center justify-between px-4">
          <Link href="/" aria-label="FEG, retour à l’accueil">
            <Image src="/logo (1).png" alt="Fédération des Entreprises du Gabon" width={398} height={72} priority className="h-10 w-auto" />
          </Link>

          <nav ref={navRef} aria-label="Navigation principale" className="hidden items-center gap-1 xl:flex">
            {nav.map((item) => {
              if (!item.children) {
                return (
                  <Link key={item.label} href={item.href!} className={itemClass(item)} aria-current={isActive(item) ? "page" : undefined}>
                    {item.label}
                  </Link>
                );
              }
              const open = openMenu === item.label;
              return (
                <div
                  key={item.label}
                  className="relative"
                  onPointerEnter={(e) => e.pointerType === "mouse" && setOpenMenu(item.label)}
                  onPointerLeave={(e) => e.pointerType === "mouse" && setOpenMenu(null)}
                >
                  <button
                    type="button"
                    className={itemClass(item)}
                    aria-expanded={open}
                    // Au clavier (detail === 0) le bouton ouvre et ferme ; à la souris, le survol a déjà ouvert.
                    onClick={(e) => setOpenMenu(open && e.detail === 0 ? null : item.label)}
                  >
                    {item.label}
                    <ChevronDown aria-hidden="true" size={16} />
                  </button>
                  {open && (
                    <div className="absolute left-0 top-full pt-2">
                      <ul className="min-w-[220px] rounded-xl border border-gray-200 bg-white py-2 shadow-lg">
                        {item.children.map((c) => (
                          <li key={c.href}>
                            <Link
                              href={c.href}
                              onClick={() => setOpenMenu(null)}
                              className="block px-5 py-2.5 text-[15px] text-gray-800 hover:bg-olive-50 hover:text-primary-950"
                            >
                              {c.label}
                            </Link>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              );
            })}
            <Link
              href="/devenir-membre"
              className="ml-3 rounded-lg bg-bronze px-5 py-2.5 text-[15px] font-bold text-primary-950 transition-colors duration-200 hover:bg-bronze-light"
            >
              Devenir membre
            </Link>
          </nav>

          <button
            type="button"
            className="-mr-2 p-2 text-primary-950 xl:hidden"
            aria-expanded={mobileOpen}
            aria-controls="menu-mobile"
            aria-label={mobileOpen ? "Fermer le menu" : "Ouvrir le menu"}
            onClick={() => setMobileOpen((o) => !o)}
          >
            {mobileOpen ? <X size={28} /> : <Menu size={28} />}
          </button>
        </div>
      </header>

      {mobileOpen && (
        <div id="menu-mobile" className="fixed inset-x-0 bottom-0 top-20 z-40 overflow-y-auto bg-white px-4 pb-10 pt-4 xl:hidden">
          <nav aria-label="Navigation mobile">
            <ul>
              {nav.map((item) => {
                const open = mobileSection === item.label;
                const cls = `flex w-full items-center justify-between py-4 text-left text-lg ${
                  isActive(item) ? "font-bold text-primary-950" : "font-medium text-gray-800"
                }`;
                return (
                  <li key={item.label} className="border-b border-gray-200">
                    {item.children ? (
                      <>
                        <button type="button" className={cls} aria-expanded={open} onClick={() => setMobileSection(open ? null : item.label)}>
                          {item.label}
                          <ChevronDown aria-hidden="true" size={20} className={open ? "rotate-180" : ""} />
                        </button>
                        {open && (
                          <ul className="pb-3 pl-4">
                            {item.children.map((c) => (
                              <li key={c.href}>
                                <Link href={c.href} onClick={() => setMobileOpen(false)} className="block py-2.5 text-gray-700">
                                  {c.label}
                                </Link>
                              </li>
                            ))}
                          </ul>
                        )}
                      </>
                    ) : (
                      <Link href={item.href!} onClick={() => setMobileOpen(false)} className={cls}>
                        {item.label}
                      </Link>
                    )}
                  </li>
                );
              })}
            </ul>
          </nav>
          <Link href="/devenir-membre" onClick={() => setMobileOpen(false)} className="bouton bouton-kaki mt-8">
            Devenir membre
          </Link>
        </div>
      )}
    </>
  );
}
