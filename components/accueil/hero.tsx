"use client";

import { AnimatePresence, motion, useInView } from "framer-motion";
import { ChevronLeft, ChevronRight, Pause, Play } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useEffect, useRef, useState, type CSSProperties } from "react";

// `foyer` : point de la photo à garder visible quand elle est recadrée (0 à 1).
const slides = [
  {
    nom: "La FEG",
    titre: "Ensemble, faisons grandir les entreprises du Gabon",
    texte: "La FEG représente, informe et accompagne plus de 1 100 entreprises gabonaises, de la PME au grand groupe.",
    image: "/images/accueil/hero-feg.webp",
    foyer: [0.74, 0.35],
    href: "/la-feg?tab=a-propos",
    bouton: "Découvrir la FEG",
  },
  {
    nom: "Événements",
    titre: "Des rencontres qui font avancer les affaires",
    texte: "Assemblées générales, forums et salons : des moments pour échanger avec des décideurs et trouver des partenaires.",
    image: "/images/accueil/hero-evenements.webp",
    foyer: [0.52, 0.5],
    href: "/activite/evenements",
    bouton: "Voir les événements",
  },
  {
    nom: "Adhésion",
    titre: "Rejoignez le patronat gabonais",
    texte: "Faites entendre votre voix et profitez des formations, des informations et du réseau de la FEG.",
    image: "/images/accueil/hero-adhesion.webp",
    foyer: [0.56, 0.5],
    href: "/devenir-membre",
    bouton: "Devenir membre",
  },
  {
    nom: "Publications",
    titre: "Des documents utiles pour bien décider",
    texte: "Charte, guides et textes juridiques : retrouvez les publications de la FEG et de ses partenaires.",
    image: "/images/accueil/hero-publications.webp",
    foyer: [0.6, 0.45],
    href: "/publications",
    bouton: "Lire les publications",
  },
  {
    nom: "Contact",
    titre: "Une équipe à votre écoute à Libreville",
    texte: "Nos bureaux sont à l’immeuble Odyssée, boulevard de l’Indépendance. Passez nous voir, appelez ou écrivez-nous.",
    image: "/images/accueil/hero-siege.webp",
    foyer: [0.42, 0.3],
    href: "/contact",
    bouton: "Nous contacter",
  },
];

const DUREE = 1100;
const COURBE = "cubic-bezier(0.7, 0, 0.2, 1)";

type Rect = { x: number; y: number; w: number; h: number };
type Mesures = { W: number; H: number; cartes: Rect[] };

const borner = (v: number, min: number, max: number) => Math.min(Math.max(v, min), max);

// La photo garde toujours la taille de la bannière : on la réduit et on la
// découpe à la forme de la carte. Elle peut ainsi s'ouvrir sans se déformer.
function enCarte({ W, H }: Mesures, c: Rect, [fx, fy]: number[]) {
  const s = Math.max(c.w / W, c.h / H);
  const x = borner(c.x + c.w / 2 - fx * s * W, c.x + c.w - s * W, c.x);
  const y = borner(c.y + c.h / 2 - fy * s * H, c.y + c.h - s * H, c.y);
  return {
    clip: `inset(${c.y}px ${W - c.x - c.w}px ${H - c.y - c.h}px ${c.x}px round 14px)`,
    photo: `translate(${x}px, ${y}px) scale(${s})`,
  };
}

const PLEIN = { clip: "inset(0px 0px 0px 0px round 0px)", photo: "translate(0px, 0px) scale(1)" };

function Titre({ children }: { children: string }) {
  return (
    <>
      {children.split(" ").map((mot, i) => (
        <span key={i}>
          <span className="-mb-[0.18em] inline-block overflow-hidden pb-[0.18em] align-bottom">
            <span className="hero-mot inline-block" style={{ animationDelay: `${180 + i * 55}ms` }}>
              {mot}
            </span>
          </span>{" "}
        </span>
      ))}
    </>
  );
}

export default function Hero() {
  // File d'attente : le premier est affiché en grand, les trois suivants sont en
  // cartes, le dernier attend hors champ.
  const [file, setFile] = useState(slides.map((_, i) => i));
  const [mesures, setMesures] = useState<Mesures | null>(null);
  const [pret, setPret] = useState(false);
  const [retour, setRetour] = useState(false);
  const [survol, setSurvol] = useState<number | null>(null);
  const [retenu, setRetenu] = useState(false);
  const [pause, setPause] = useState(false);

  const scene = useRef<HTMLElement>(null);
  const places = useRef<HTMLUListElement>(null);
  const occupe = useRef(false);
  const doigt = useRef<number | null>(null);
  const visible = useInView(scene, { amount: 0.35 });

  useEffect(() => {
    const mesurer = () => {
      const s = scene.current!.getBoundingClientRect();
      const cartes = [...places.current!.children].map((li) => {
        const r = li.getBoundingClientRect();
        return { x: r.left - s.left, y: r.top - s.top, w: r.width, h: r.height };
      });
      const pas = cartes[1].x - cartes[0].x;
      cartes.push({ ...cartes[2], x: cartes[2].x + pas });
      setMesures({ W: s.width, H: s.height, cartes });
    };
    mesurer();
    const observateur = new ResizeObserver(mesurer);
    observateur.observe(scene.current!);
    observateur.observe(places.current!);
    const t = setTimeout(() => setPret(true), 120);
    return () => {
      observateur.disconnect();
      clearTimeout(t);
    };
  }, []);

  const avancer = (rang: number) => {
    if (occupe.current) return;
    occupe.current = true;
    setTimeout(() => (occupe.current = false), DUREE - 150);
    setSurvol(null);
    setRetenu(false);
    setRetour(rang < 0);
    setFile((f) => (rang < 0 ? [f[f.length - 1], ...f.slice(0, -1)] : [f[rang], ...f.slice(1).filter((i) => i !== f[rang]), f[0]]));
  };

  const slide = slides[file[0]];
  const enMarche = pret && visible && !pause && !retenu;

  const styles = (i: number) => {
    const rang = file.indexOf(i);
    if (!mesures) return { z: 1, ...PLEIN, opacite: rang === 0 ? 1 : 0, transition: "none", carte: undefined };
    const dernier = file.length - 1;
    const place = mesures.cartes[pret ? Math.min(rang, 4) - 1 : 3] ?? mesures.cartes[3];
    const carte = survol === i && rang > 0 ? { ...place, y: place.y - 10 } : place;
    const vitesse = survol !== null ? 350 : DUREE;
    // La photo qui s'en va reste en place, sous la nouvelle, jusqu'à la fin.
    // En marche arrière, c'est la nouvelle qui attend sous l'ancienne.
    const fige = (rang === dernier && !retour) || (rang === 0 && retour);
    return {
      z: rang === 0 ? 2 : rang === dernier ? 1 : 3,
      ...(rang === 0 ? PLEIN : enCarte(mesures, carte, slides[i].foyer)),
      opacite: rang === 0 || (pret && rang < dernier) ? 1 : 0,
      transition: fige ? `all 0s linear ${rang === 0 ? 0 : DUREE}ms` : `all ${vitesse}ms ${survol !== null ? "ease-out" : COURBE}`,
      carte,
    };
  };

  return (
    <section
      ref={scene}
      aria-roledescription="carrousel"
      aria-label="À la une"
      className="hero relative isolate touch-pan-y overflow-hidden bg-primary-950"
      onTouchStart={(e) => (doigt.current = e.touches[0].clientX)}
      onTouchEnd={(e) => {
        const dx = e.changedTouches[0].clientX - (doigt.current ?? 0);
        if (Math.abs(dx) > 50) avancer(dx < 0 ? 1 : -1);
      }}
    >
      {slides.map((s, i) => {
        const e = styles(i);
        const grand = file[0] === i;
        if (!grand && !mesures) return null;
        return (
          <div
            key={s.nom}
            aria-hidden="true"
            className="pointer-events-none absolute inset-0 motion-reduce:!transition-none"
            style={{ zIndex: e.z, clipPath: e.clip, opacity: e.opacite, transition: e.transition }}
          >
            <div className="absolute inset-0 origin-top-left motion-reduce:!transition-none" style={{ transform: e.photo, transition: e.transition }}>
              <div
                className="absolute inset-0 motion-reduce:!transform-none"
                style={{
                  transform: `scale(${grand && pret ? 1.06 : 1})`,
                  transition: grand ? "transform 9s ease-out" : `transform ${DUREE}ms ${COURBE}`,
                }}
              >
                <Image
                  src={s.image}
                  alt=""
                  fill
                  preload={i === 0}
                  sizes="100vw"
                  className="object-cover"
                  style={{ objectPosition: `${s.foyer[0] * 100}% ${s.foyer[1] * 100}%` }}
                />
              </div>
            </div>
            <div className="hero-voile absolute inset-0 transition-opacity duration-1000" style={{ opacity: grand || (i === file[file.length - 1] && !retour) ? 1 : 0 }} />
          </div>
        );
      })}

      {/* Les cartes cliquables suivent les photos. */}
      {mesures &&
        slides.map((s, i) => {
          const rang = file.indexOf(i);
          const e = styles(i);
          const actif = pret && rang > 0 && rang < file.length - 1;
          const c = rang === 0 ? mesures.cartes[0] : e.carte!;
          const style: CSSProperties = {
            width: c.w,
            height: c.h,
            transform: `translate(${c.x}px, ${c.y}px)`,
            opacity: actif ? 1 : 0,
            visibility: actif ? "visible" : "hidden",
            transition: rang === 0 || !actif ? "opacity 200ms, visibility 0s 200ms, transform 0s 300ms" : e.transition,
          };
          return (
            <button
              key={s.nom}
              type="button"
              tabIndex={actif ? 0 : -1}
              onClick={() => avancer(rang)}
              onPointerEnter={(ev) => ev.pointerType === "mouse" && !occupe.current && (setSurvol(i), setRetenu(true))}
              onPointerLeave={() => (setSurvol(null), setRetenu(false))}
              className="absolute left-0 top-0 z-[4] flex items-end rounded-[14px] bg-gradient-to-t from-primary-950/90 via-primary-950/20 to-transparent p-3 text-left text-sm font-bold leading-tight text-white shadow-[0_24px_48px_-16px_rgba(0,0,0,0.55)] ring-1 ring-inset ring-white/25 motion-reduce:!transition-none md:p-4 md:text-lg"
              style={style}
            >
              <span className="sr-only">Afficher : </span>
              {s.nom}
            </button>
          );
        })}

      <div className="container pointer-events-none relative z-[5] mx-auto flex h-full flex-col justify-end gap-7 px-4 pb-6 pt-20 md:pb-10 lg:flex-row lg:items-end lg:justify-between lg:gap-10">
        <div className="max-w-xl text-white lg:flex-1 lg:self-center xl:max-w-2xl">
          <AnimatePresence mode="wait" initial={false}>
            <motion.div key={slide.nom} exit={{ opacity: 0, y: -14 }} transition={{ duration: 0.22, ease: "easeIn" }}>
              <h1 className="text-[2.2rem] font-bold leading-[1.08] tracking-tight text-balance md:text-6xl md:leading-[1.05] lg:text-[3.25rem] xl:text-[3.75rem]">
                <Titre>{slide.titre}</Titre>
              </h1>
              <div className="hero-suite">
                <p className="mt-5 max-w-lg text-base leading-relaxed text-white/90 md:text-lg">{slide.texte}</p>
                <Link href={slide.href} className="bouton bouton-kaki pointer-events-auto mt-6 md:mt-8">
                  {slide.bouton}
                </Link>
              </div>
            </motion.div>
          </AnimatePresence>
        </div>

        <div className="lg:shrink-0">
          {/* Emplacements vides : ils donnent leur position et leur taille aux cartes. */}
          <ul ref={places} aria-hidden="true" className="flex gap-2.5 md:gap-4">
            <li className="h-[5.5rem] flex-1 md:h-44 lg:aspect-[7/10] lg:h-[clamp(184px,27svh,280px)] lg:flex-none" />
            <li className="h-[5.5rem] flex-1 md:h-44 lg:aspect-[7/10] lg:h-[clamp(184px,27svh,280px)] lg:flex-none" />
            <li className="h-[5.5rem] flex-1 md:h-44 lg:hidden lg:aspect-[7/10] lg:h-[clamp(184px,27svh,280px)] lg:flex-none xl:block" />
          </ul>
          <div className="pointer-events-auto mt-4 flex items-center gap-2 text-white md:mt-5">
            <Commande nom="Précédent" onClick={() => avancer(-1)}>
              <ChevronLeft size={20} />
            </Commande>
            <Commande nom="Suivant" onClick={() => avancer(1)}>
              <ChevronRight size={20} />
            </Commande>
            <span className="motion-reduce:hidden">
              <Commande nom={pause ? "Reprendre le défilement" : "Arrêter le défilement"} onClick={() => setPause(!pause)}>
                {pause ? <Play size={16} /> : <Pause size={16} />}
              </Commande>
            </span>
            <div className="ml-3 h-0.5 flex-1 overflow-hidden rounded-full bg-white/25 motion-reduce:hidden">
              <div
                key={file[0]}
                className="hero-temps h-full origin-left bg-bronze-light"
                style={{ animationPlayState: enMarche ? "running" : "paused" }}
                onAnimationEnd={() => avancer(1)}
              />
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

function Commande({ nom, onClick, children }: { nom: string; onClick: () => void; children: React.ReactNode }) {
  return (
    <button
      type="button"
      aria-label={nom}
      onClick={onClick}
      className="grid h-11 w-11 place-items-center rounded-full border border-white/50 bg-primary-950/50 transition-colors duration-200 hover:border-white hover:bg-white hover:text-primary-950"
    >
      {children}
    </button>
  );
}
