"use client";

import { useInView, useReducedMotion } from "framer-motion";
import { ChevronLeft, ChevronRight } from "lucide-react";
import Image from "next/image";
import { useEffect, useRef, useState, type CSSProperties, type PointerEvent, type ReactNode, type RefObject, type TouchEvent } from "react";

// `foyer` : point de la photo à garder visible quand elle est recadrée (0 à 1).
export const slides = [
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

export const DUREE = 1100;
const COURBE = "cubic-bezier(0.7, 0, 0.2, 1)";
const ATTENTE = 6500;

type Rect = { x: number; y: number; w: number; h: number };
type Mesures = { W: number; H: number; cartes: Rect[] };

/**
 * File d'attente des photos : la première est affichée, les suivantes attendent.
 * Le défilement est automatique, et s'arrête pour de bon dès que le visiteur
 * choisit lui-même une photo.
 */
export function useCarrousel(scene: RefObject<HTMLElement | null>) {
  const [file, setFile] = useState(slides.map((_, i) => i));
  const [retour, setRetour] = useState(false);
  const [retenu, setRetenu] = useState(false);
  const [auto, setAuto] = useState(true);
  const occupe = useRef(false);
  const doigt = useRef(0);
  const visible = useInView(scene, { amount: 0.35 });
  const calme = useReducedMotion();

  const avancer = (rang: number) => {
    if (occupe.current) return;
    occupe.current = true;
    setTimeout(() => (occupe.current = false), DUREE - 150);
    setRetenu(false);
    setRetour(rang < 0);
    setFile((f) => (rang < 0 ? [f[f.length - 1], ...f.slice(0, -1)] : [f[rang], ...f.slice(1).filter((i) => i !== f[rang]), f[0]]));
  };
  const choisir = (rang: number) => {
    setAuto(false);
    avancer(rang);
  };

  useEffect(() => {
    if (!auto || retenu || calme || !visible) return;
    const t = setTimeout(() => avancer(1), ATTENTE);
    return () => clearTimeout(t);
  }, [file, auto, retenu, calme, visible]);

  const toucher = {
    onTouchStart: (e: TouchEvent) => void (doigt.current = e.touches[0].clientX),
    onTouchEnd: (e: TouchEvent) => {
      const dx = e.changedTouches[0].clientX - doigt.current;
      if (Math.abs(dx) > 50) choisir(dx < 0 ? 1 : -1);
    },
  };

  return { file, slide: slides[file[0]], retour, choisir, setRetenu, occupe, toucher };
}

export type Carrousel = ReturnType<typeof useCarrousel>;

/** Donne la position de la souris (-1 à 1) aux styles, pour décaler les plans. */
export const suivreSouris = {
  onPointerMove: (e: PointerEvent<HTMLElement>) => {
    if (e.pointerType !== "mouse") return;
    const r = e.currentTarget.getBoundingClientRect();
    e.currentTarget.style.setProperty("--sx", String(((e.clientX - r.left) / r.width) * 2 - 1));
    e.currentTarget.style.setProperty("--sy", String(((e.clientY - r.top) / r.height) * 2 - 1));
  },
};

const borner = (v: number, min: number, max: number) => Math.min(Math.max(v, min), max);

// La photo garde toujours la taille du cadre : on la réduit et on la découpe à
// la forme de la carte. Elle peut ainsi s'ouvrir sans se déformer.
function enCarte({ W, H }: Mesures, c: Rect, [fx, fy]: number[]) {
  const s = Math.max(c.w / W, c.h / H);
  const x = borner(c.x + c.w / 2 - fx * s * W, c.x + c.w - s * W, c.x);
  const y = borner(c.y + c.h / 2 - fy * s * H, c.y + c.h - s * H, c.y);
  return {
    clip: `inset(${c.y}px ${W - c.x - c.w}px ${H - c.y - c.h}px ${c.x}px round 16px)`,
    photo: `translate(${x}px, ${y}px) scale(${s})`,
  };
}

/**
 * Photos plein cadre et cartes en attente. `places` contient un emplacement vide
 * par carte visible : il donne sa position et sa taille, même hors du cadre.
 */
export function Photos({
  carrousel,
  cadre,
  places,
  rayon = 0,
  voile = "",
}: {
  carrousel: Carrousel;
  cadre: RefObject<HTMLElement | null>;
  places: RefObject<HTMLElement | null>;
  rayon?: number;
  voile?: string;
}) {
  const { file, retour, choisir, setRetenu, occupe } = carrousel;
  const [mesures, setMesures] = useState<Mesures | null>(null);
  const [pret, setPret] = useState(false);
  const [survol, setSurvol] = useState<number | null>(null);

  useEffect(() => {
    const mesurer = () => {
      const s = cadre.current!.getBoundingClientRect();
      const cartes = [...places.current!.children]
        .map((li) => li.getBoundingClientRect())
        .filter((r) => r.width > 0)
        .map((r) => ({ x: r.left - s.left, y: r.top - s.top, w: r.width, h: r.height }));
      // Dernier emplacement, invisible : les cartes entrent par là.
      const fin = cartes[cartes.length - 1];
      cartes.push({ ...fin, x: fin.x + fin.w * 0.7 });
      setMesures({ W: s.width, H: s.height, cartes });
    };
    mesurer();
    const observateur = new ResizeObserver(mesurer);
    observateur.observe(cadre.current!);
    observateur.observe(places.current!);
    const t = setTimeout(() => setPret(true), 120);
    return () => {
      observateur.disconnect();
      clearTimeout(t);
    };
  }, [cadre, places]);

  const plein = { clip: `inset(0px 0px 0px 0px round ${rayon}px)`, photo: "translate(0px, 0px) scale(1)" };
  const dernier = file.length - 1;

  const styles = (i: number) => {
    const rang = file.indexOf(i);
    if (!mesures) return { z: 1, ...plein, opacite: rang === 0 ? 1 : 0, transition: "none", carte: undefined, actif: false };
    const visibles = mesures.cartes.length - 1;
    const actif = pret && rang > 0 && rang <= visibles;
    const place = mesures.cartes[actif ? rang - 1 : visibles];
    const carte = survol === i && actif ? { ...place, y: place.y - 10 } : place;
    // La photo qui s'en va reste en place, sous la nouvelle, jusqu'à la fin.
    // En marche arrière, c'est la nouvelle qui attend sous l'ancienne.
    const fige = (rang === dernier && !retour) || (rang === 0 && retour);
    return {
      z: rang === 0 ? 2 : rang === dernier ? 1 : 3,
      ...(rang === 0 ? plein : enCarte(mesures, carte, slides[i].foyer)),
      opacite: rang === 0 || actif ? 1 : 0,
      transition: fige
        ? `all 0s linear ${rang === 0 ? 0 : DUREE}ms`
        : survol !== null
          ? "all 350ms ease-out"
          : `all ${DUREE}ms ${COURBE}`,
      carte,
      actif,
    };
  };

  return (
    <>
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
              <div className="hero-photo absolute inset-0">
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
                    className="object-cover saturate-[0.85]"
                    style={{ objectPosition: `${s.foyer[0] * 100}% ${s.foyer[1] * 100}%` }}
                  />
                </div>
              </div>
            </div>
            {voile && (
              <div
                className={`absolute inset-0 transition-opacity duration-1000 ${voile}`}
                style={{ opacity: grand || (i === file[dernier] && !retour) ? 1 : 0 }}
              />
            )}
          </div>
        );
      })}

      {/* Les cartes cliquables suivent les photos. */}
      {mesures &&
        slides.map((s, i) => {
          const rang = file.indexOf(i);
          const e = styles(i);
          const c = rang === 0 ? mesures.cartes[0] : e.carte!;
          const style: CSSProperties = {
            width: c.w,
            height: c.h,
            transform: `translate(${c.x}px, ${c.y}px)`,
            opacity: e.actif ? 1 : 0,
            visibility: e.actif ? "visible" : "hidden",
            transition: e.actif ? e.transition : "opacity 200ms, visibility 0s 200ms, transform 0s 300ms",
          };
          return (
            <button
              key={s.nom}
              type="button"
              tabIndex={e.actif ? 0 : -1}
              onClick={() => {
                setSurvol(null);
                choisir(rang);
              }}
              onPointerEnter={(ev) => ev.pointerType === "mouse" && !occupe.current && (setSurvol(i), setRetenu(true))}
              onPointerLeave={() => (setSurvol(null), setRetenu(false))}
              className="absolute left-0 top-0 z-[4] flex items-end rounded-2xl bg-gradient-to-t from-black/70 via-transparent to-transparent p-2.5 text-left text-[13px] font-bold leading-tight text-white shadow-[0_24px_48px_-16px_rgba(0,0,0,0.5)] motion-reduce:!transition-none md:p-4 md:text-base"
              style={style}
            >
              <span className="sr-only">Afficher : </span>
              {s.nom}
            </button>
          );
        })}
    </>
  );
}

export function Titre({ children }: { children: string }) {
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

export function Fleches({ carrousel, className }: { carrousel: Carrousel; className: string }) {
  const fleche = (nom: string, sens: number, icone: ReactNode) => (
    <button
      type="button"
      aria-label={nom}
      onClick={() => carrousel.choisir(sens)}
      className={`grid h-11 w-11 place-items-center rounded-full border transition-colors duration-200 ${className}`}
    >
      {icone}
    </button>
  );
  return (
    <div className="flex gap-2">
      {fleche("Précédent", -1, <ChevronLeft size={20} />)}
      {fleche("Suivant", 1, <ChevronRight size={20} />)}
    </div>
  );
}
