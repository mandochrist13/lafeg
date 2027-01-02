"use client";

import Link from "next/link";
import Image from "next/image";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";

interface NavItem {
  label: string;
  /** Préfixes d'URL pour lesquels la rubrique est marquée comme active. */
  match: string[];
  href?: string;
  children?: { label: string; href: string }[];
}

const nav: NavItem[] = [
  {
    label: "La FEG",
    match: ["/la-feg"],
    children: [
      { label: "À propos", href: "/la-feg?tab=a-propos" },
      { label: "Le président", href: "/la-feg?tab=presidence" },
      { label: "La gouvernance", href: "/la-feg?tab=gouvernance" },
      { label: "Notre histoire", href: "/la-feg?tab=histoire" },
      { label: "Nos valeurs", href: "/la-feg?tab=valeurs" },
      { label: "Notre mission", href: "/la-feg?tab=mission" },
      { label: "Nos services", href: "/la-feg?tab=services" },
    ],
  },
  { label: "Membres", match: ["/membre"], href: "/membre" },
  {
    label: "Activités",
    match: ["/activite"],
    children: [
      { label: "Actualités", href: "/activite/actualites" },
      { label: "Agenda", href: "/activite/agenda" },
      { label: "Communiqués", href: "/activite/communiques" },
      { label: "Événements", href: "/activite/evenements" },
    ],
  },
  {
    label: "Publications",
    match: ["/documentation", "/presse-media", "/publications"],
    children: [
      { label: "Documentation", href: "/documentation" },
      { label: "Nos publications", href: "/publications" },
      { label: "Presse et médias", href: "/presse-media" },
    ],
  },
  { label: "Contact", match: ["/contact"], href: "/contact" },
];

const ease = [0.22, 1, 0.36, 1] as const;

export default function Header() {
  const pathname = usePathname() ?? "/";
  const home = pathname === "/";
  const [overDark, setOverDark] = useState(home);
  const [hidden, setHidden] = useState(false);
  const [openMenu, setOpenMenu] = useState<string | null>(null);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [mobileSection, setMobileSection] = useState<string | null>(null);
  const navRef = useRef<HTMLElement>(null);

  // Transparent sur l'ouverture verte, blanc ensuite ; s'efface quand on descend.
  useEffect(() => {
    let last = window.scrollY;
    const onScroll = () => {
      const y = window.scrollY;
      const dark = document.querySelector('[data-entete="sombre"]');
      setOverDark(!!dark && dark.getBoundingClientRect().bottom > 72);
      if (Math.abs(y - last) > 6) {
        setHidden(y > last && y > 200);
        last = y;
      }
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [pathname]);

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
    const onClick = (e: PointerEvent) => {
      if (!navRef.current?.contains(e.target as Node)) setOpenMenu(null);
    };
    window.addEventListener("keydown", onKey);
    window.addEventListener("pointerdown", onClick);
    return () => {
      window.removeEventListener("keydown", onKey);
      window.removeEventListener("pointerdown", onClick);
    };
  }, []);

  const light = overDark || mobileOpen;
  const isActive = (item: NavItem) => item.match.some((m) => pathname.startsWith(m));
  const shown = !hidden || !!openMenu || mobileOpen;

  return (
    <>
      <a
        href="#contenu"
        className="fixed left-4 top-3 z-[60] -translate-y-20 bg-white px-4 py-2 text-primary-950 focus:translate-y-0"
      >
        Aller au contenu
      </a>

      <header
        className={`fixed inset-x-0 top-0 z-50 transition-[transform,background-color,color] duration-500 ease-sortie ${
          shown ? "translate-y-0" : "-translate-y-full"
        } ${light ? "text-white" : "bg-white text-primary-950 shadow-[0_1px_0_rgba(6,61,33,0.12)]"}`}
      >
        <div className="relative z-10 mx-auto flex h-[72px] max-w-[1400px] items-center justify-between px-6 lg:px-10">
          <Link href="/" aria-label="FEG, retour à l’accueil" className="relative block h-9 w-[199px]">
            <Image
              src="/logo (1).png"
              alt=""
              width={398}
              height={72}
              priority
              className={`absolute inset-0 h-9 w-auto transition-opacity duration-300 ${light ? "opacity-0" : "opacity-100"}`}
            />
            <span className={`absolute inset-0 flex items-center gap-3 transition-opacity duration-300 ${light ? "opacity-100" : "opacity-0"}`}>
              <Image src="/images/logo.png" alt="" width={188} height={169} priority className="h-11 w-auto" />
              <span className="whitespace-nowrap text-sm font-bold leading-[1.15] text-white">
                Fédération des
                <br />
                Entreprises du Gabon
              </span>
            </span>
          </Link>

          <nav ref={navRef} aria-label="Navigation principale" className="hidden items-center gap-1 lg:flex">
            {nav.map((item) => {
              const open = openMenu === item.label;
              const mark = (
                <span
                  aria-hidden="true"
                  className={`absolute bottom-0.5 left-1/2 h-1.5 w-1.5 -translate-x-1/2 rounded-full bg-bronze transition-transform duration-300 ease-sortie ${
                    isActive(item) ? "scale-100" : "scale-0 group-hover:scale-100"
                  }`}
                />
              );
              const cls = "group relative flex items-center gap-1.5 px-4 py-3 font-medium";
              if (!item.children) {
                return (
                  <Link key={item.label} href={item.href!} className={cls} aria-current={isActive(item) ? "page" : undefined}>
                    {item.label}
                    {mark}
                  </Link>
                );
              }
              return (
                <div
                  key={item.label}
                  className="relative"
                  onPointerEnter={(e) => e.pointerType === "mouse" && setOpenMenu(item.label)}
                  onPointerLeave={(e) => e.pointerType === "mouse" && setOpenMenu(null)}
                >
                  <button
                    type="button"
                    className={cls}
                    aria-expanded={open}
                    onClick={(e) => setOpenMenu(open && e.detail === 0 ? null : item.label)}
                  >
                    {item.label}
                    <svg aria-hidden="true" viewBox="0 0 10 6" className={`h-1.5 w-2.5 transition-transform duration-300 ${open ? "rotate-180" : ""}`}>
                      <path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" strokeWidth="1.5" />
                    </svg>
                    {mark}
                  </button>
                  <AnimatePresence>
                    {open && (
                      <motion.ul
                        initial={{ opacity: 0, clipPath: "inset(0 0 100% 0)" }}
                        animate={{ opacity: 1, clipPath: "inset(0 0 0% 0)" }}
                        exit={{ opacity: 0, clipPath: "inset(0 0 100% 0)" }}
                        transition={{ duration: 0.32, ease }}
                        className="absolute left-0 top-full min-w-[232px] bg-white py-3 text-primary-950"
                      >
                        {item.children.map((c) => (
                          <li key={c.href}>
                            <Link
                              href={c.href}
                              onClick={() => setOpenMenu(null)}
                              className="block px-5 py-2.5 transition-colors duration-200 hover:bg-olive-100 focus-visible:bg-olive-100"
                            >
                              {c.label}
                            </Link>
                          </li>
                        ))}
                      </motion.ul>
                    )}
                  </AnimatePresence>
                </div>
              );
            })}
            <Link
              href="/devenir-membre"
              className={`ml-4 px-5 py-2.5 font-bold transition-colors duration-300 ${
                light ? "bg-white text-primary-950 hover:bg-bronze-light" : "bg-primary-950 text-white hover:bg-primary-700"
              }`}
            >
              Adhérer
            </Link>
          </nav>

          <button
            type="button"
            className="relative -mr-2 h-11 w-11 lg:hidden"
            aria-expanded={mobileOpen}
            aria-controls="menu-mobile"
            aria-label={mobileOpen ? "Fermer le menu" : "Ouvrir le menu"}
            onClick={() => setMobileOpen((o) => !o)}
          >
            <span className={`absolute left-2 right-2 top-1/2 h-0.5 bg-current transition-transform duration-300 ease-sortie ${mobileOpen ? "rotate-45" : "-translate-y-1"}`} />
            <span className={`absolute left-2 right-2 top-1/2 h-0.5 bg-current transition-transform duration-300 ease-sortie ${mobileOpen ? "-rotate-45" : "translate-y-1"}`} />
          </button>
        </div>
      </header>

      {/* Hors du <header> : sa transformation ferait de lui le repère des éléments fixes. */}
      <AnimatePresence>
        {mobileOpen && (
          <motion.div
            id="menu-mobile"
            initial={{ clipPath: "inset(0 0 100% 0)" }}
            animate={{ clipPath: "inset(0 0 0% 0)" }}
            exit={{ clipPath: "inset(0 0 100% 0)" }}
            transition={{ duration: 0.5, ease }}
            className="fixed inset-0 z-40 flex flex-col overflow-y-auto bg-primary-950 px-6 pb-10 pt-[88px] text-white lg:hidden"
          >
            <nav aria-label="Navigation mobile">
              <ul>
                {nav.map((item) => {
                  const open = mobileSection === item.label;
                  const cls = "flex w-full items-center justify-between py-3.5 text-left font-hyundai-head text-3xl font-medium tracking-[-0.02em]";
                  return (
                    <li key={item.label} className="border-b border-white/15">
                      {item.children ? (
                        <>
                          <button type="button" className={cls} aria-expanded={open} onClick={() => setMobileSection(open ? null : item.label)}>
                            {item.label}
                            <svg aria-hidden="true" viewBox="0 0 10 6" className={`h-2 w-3.5 transition-transform duration-300 ${open ? "rotate-180" : ""}`}>
                              <path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" strokeWidth="1.5" />
                            </svg>
                          </button>
                          <AnimatePresence initial={false}>
                            {open && (
                              <motion.ul
                                initial={{ height: 0 }}
                                animate={{ height: "auto" }}
                                exit={{ height: 0 }}
                                transition={{ duration: 0.35, ease }}
                                className="overflow-hidden"
                              >
                                {item.children.map((c) => (
                                  <li key={c.href} className="last:pb-4">
                                    <Link href={c.href} onClick={() => setMobileOpen(false)} className="block py-2.5 text-lg text-white/85">
                                      {c.label}
                                    </Link>
                                  </li>
                                ))}
                              </motion.ul>
                            )}
                          </AnimatePresence>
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
            <Link href="/devenir-membre" onClick={() => setMobileOpen(false)} className="bouton-clair mt-8 self-start">
              Adhérer à la FEG
            </Link>
          </motion.div>
        )}
      </AnimatePresence>

      {!home && <div className="h-[72px]" />}
    </>
  );
}
