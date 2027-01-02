"use client";

import Image from "next/image";
import Link from "next/link";
import { useRef } from "react";
import { FileText, Megaphone, Users, type LucideIcon } from "lucide-react";
import { motion, useScroll, useSpring, useTransform, type MotionValue } from "framer-motion";

interface Avantage {
  title: string;
  text: string;
  icon: LucideIcon;
  image: string;
  alt: string;
  position: string;
  points: { value: string; label?: string }[];
}

const avantages: Avantage[] = [
  {
    title: "Réseau et influence",
    text: "Rejoignez un réseau de plus de 1 100 entreprises représentant 80 % du PIB gabonais. Ensemble, nous défendons les intérêts du secteur privé et négocions avec les pouvoirs publics.",
    icon: Users,
    image: "/images/hero-business-gabon.jpg",
    alt: "Deux collègues se félicitent autour d’une table de travail",
    position: "object-center",
    points: [
      { value: "+1 100", label: "entreprises" },
      { value: "80 %", label: "du PIB" },
      { value: "90 %", label: "de l’emploi" },
    ],
  },
  {
    title: "Représentation et plaidoyer",
    text: "La FEG est votre porte-parole auprès de l’État et des institutions internationales. Nous contribuons aux politiques publiques et renforçons votre visibilité.",
    icon: Megaphone,
    image: "/images/hero-networking.jpg",
    alt: "Une salle de conférence prête à accueillir une assemblée",
    position: "object-center",
    points: [{ value: "État" }, { value: "Syndicats" }, { value: "Institutions" }],
  },
  {
    title: "Services et accompagnement",
    text: "Formations professionnelles, analyses économiques et juridiques, opportunités d’affaires : nous vous accompagnons à chaque étape.",
    icon: FileText,
    image: "/images/hero-publications.jpg",
    alt: "Une réunion de travail autour de documents",
    position: "object-[70%_50%]",
    points: [{ value: "Formations" }, { value: "Analyses" }, { value: "Opportunités" }],
  },
];

// Portion du défilement pendant laquelle chaque feuille tourne.
const tours: [number, number][] = [
  [0.14, 0.42],
  [0.58, 0.86],
];

function Photo({ a }: { a: Avantage }) {
  return (
    <div className="relative h-full w-full overflow-hidden bg-primary-950">
      <Image src={a.image} alt={a.alt} fill sizes="(min-width: 1024px) 560px, 100vw" className={`object-cover ${a.position}`} />
      <ul className="absolute inset-x-0 bottom-0 grid grid-cols-3 gap-2 bg-gradient-to-t from-primary-950 via-primary-950/80 to-transparent px-4 pb-6 pt-16 text-center text-white">
        {a.points.map((p) => (
          <li key={p.value}>
            <span className={`block font-bold ${p.label ? "text-2xl" : "text-base sm:text-lg"}`}>{p.value}</span>
            {p.label && <span className="block text-sm text-white/90">{p.label}</span>}
          </li>
        ))}
      </ul>
    </div>
  );
}

function Texte({ a, last, onFocus }: { a: Avantage; last: boolean; onFocus?: () => void }) {
  return (
    <div className="flex flex-col bg-white p-7 sm:p-10 xl:p-14">
      <span className="mb-6 flex h-14 w-14 items-center justify-center rounded-full bg-primary-950 text-white [@media(max-height:760px)]:lg:hidden">
        <a.icon aria-hidden="true" size={26} strokeWidth={1.75} />
      </span>
      <h3 className="text-2xl font-bold leading-tight text-primary-950 xl:text-3xl">{a.title}</h3>
      <p className="mt-4 text-lg leading-relaxed text-gray-700">{a.text}</p>
      {last && (
        <Link href="/devenir-membre" onFocus={onFocus} className="bouton bouton-vert mt-7 self-start">
          Devenir membre
        </Link>
      )}
    </div>
  );
}

/** Une feuille : le texte d'un avantage au recto, la photo du suivant au verso. */
function Feuille({ index, progress }: { index: number; progress: MotionValue<number> }) {
  const turn = useTransform(progress, tours[index], [0, 1]);
  const rotateY = useTransform(turn, [0, 1], [0, -180]);
  const zIndex = useTransform(turn, (t) => (t < 0.5 ? 20 - index : 20 + index));
  const shade = useTransform(turn, [0, 0.5, 1], [0, 0.28, 0]);

  return (
    <motion.div
      className="absolute inset-y-0 left-1/2 w-1/2 origin-left [transform-style:preserve-3d]"
      style={{ rotateY, zIndex }}
    >
      <div className="absolute inset-0 overflow-hidden rounded-r-lg [backface-visibility:hidden]">
        <div className="grid h-full items-center bg-white">
          <Texte a={avantages[index]} last={false} />
        </div>
        <motion.div aria-hidden="true" className="pointer-events-none absolute inset-0 bg-primary-950" style={{ opacity: shade }} />
      </div>
      <div className="absolute inset-0 overflow-hidden rounded-l-lg [backface-visibility:hidden] [transform:rotateY(180deg)]">
        <Photo a={avantages[index + 1]} />
        <motion.div aria-hidden="true" className="pointer-events-none absolute inset-0 bg-primary-950" style={{ opacity: shade }} />
      </div>
    </motion.div>
  );
}

function Repere({ index, progress }: { index: number; progress: MotionValue<number> }) {
  const bornes = [0, 0.28, 0.72, 1.01];
  const backgroundColor = useTransform(progress, (p) => (p >= bornes[index] && p < bornes[index + 1] ? "#063d21" : "#c9cab3"));
  return <motion.span className="h-1 w-10 rounded-full" style={{ backgroundColor }} />;
}

export default function Avantages() {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end end"] });
  const progress = useSpring(scrollYProgress, { stiffness: 140, damping: 30, restDelta: 0.0005 });

  // Au clavier, le lien de la dernière page doit être visible : on ouvre le livre à la fin.
  const ouvrirLaFin = () => {
    const el = ref.current;
    if (el) window.scrollTo({ top: el.getBoundingClientRect().bottom + window.scrollY - window.innerHeight });
  };

  const entete = (
    <div className="text-center">
      <h2 className="titre">Les avantages de l’adhésion</h2>
      <p className="mt-3 text-lg text-gray-700">Rejoignez la première organisation patronale du Gabon</p>
    </div>
  );

  return (
    <section className="bg-olive-50">
      {/* Le livre : écrans larges, sauf si le visiteur a demandé moins d'animations. */}
      <div ref={ref} className="livre relative h-[280vh]">
        <div className="sticky top-20 flex h-[calc(100vh-5rem)] flex-col items-center justify-center gap-8 overflow-hidden px-4 [@media(max-height:760px)]:gap-5">
          {entete}
          <div className="relative h-[clamp(350px,calc(100vh-19rem),540px)] w-full max-w-[1120px] [perspective:2400px]">
            <div className="absolute inset-0 rounded-lg shadow-[0_24px_50px_-20px_rgba(6,61,33,0.35)]" />
            <div className="absolute inset-y-0 left-0 w-1/2 overflow-hidden rounded-l-lg">
              <Photo a={avantages[0]} />
            </div>
            <div className="absolute inset-y-0 right-0 w-1/2 overflow-hidden rounded-r-lg">
              <div className="grid h-full items-center bg-white">
                <Texte a={avantages[2]} last onFocus={ouvrirLaFin} />
              </div>
            </div>
            {tours.map((_, i) => (
              <Feuille key={i} index={i} progress={progress} />
            ))}
            {/* Creux de la reliure */}
            <div
              aria-hidden="true"
              className="pointer-events-none absolute inset-y-0 left-1/2 z-30 w-16 -translate-x-1/2 bg-gradient-to-r from-transparent via-primary-950/20 to-transparent"
            />
          </div>
          <div aria-hidden="true" className="flex gap-3">
            {avantages.map((a, i) => (
              <Repere key={a.title} index={i} progress={progress} />
            ))}
          </div>
        </div>
      </div>

      <div className="livre-a-plat container mx-auto px-4 py-16 lg:py-24">
        {entete}
        <ul className="mt-10 grid gap-8 lg:grid-cols-3">
          {avantages.map((a, i) => (
            <li key={a.title} className="overflow-hidden rounded-xl bg-white">
              <div className="aspect-[4/3]">
                <Photo a={a} />
              </div>
              <Texte a={a} last={i === avantages.length - 1} />
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
