"use client";

import Link from "next/link";
import { useRef } from "react";
import { motion, useScroll, useTransform, type MotionValue } from "framer-motion";
import { useCalm } from "./use-calm";

const START = 1959;
const names = [
  { year: 1959, name: "Unigabon", text: "L’Union interprofessionnelle du Gabon est créée le 4 septembre 1959." },
  { year: 1978, name: "CPG", text: "Elle devient la Confédération patronale gabonaise et fédère syndicats et entreprises." },
  { year: 2022, name: "FEG", text: "La Confédération devient la Fédération des Entreprises du Gabon." },
];

function Year({ year, at, progress, calm }: { year: number; at: number; progress: MotionValue<number>; calm: boolean }) {
  const key = names.some((n) => n.year === year);
  const opacity = useTransform(progress, [at - 0.02, at + 0.01], [0.18, 1]);
  const scale = useTransform(progress, [at - 0.03, at + 0.01], [key ? 0.5 : 0.7, 1]);
  return (
    <motion.span
      style={calm ? undefined : { opacity, scale }}
      className={`block shrink-0 rounded-full ${
        key ? "h-3 w-3 bg-primary-950 lg:h-7 lg:w-7" : "h-[3px] w-[3px] bg-bronze lg:h-2 lg:w-2"
      }`}
    />
  );
}

function Name({ item, at, progress, calm }: { item: (typeof names)[number]; at: number; progress: MotionValue<number>; calm: boolean }) {
  const opacity = useTransform(progress, [at - 0.02, at + 0.08], [0.15, 1]);
  return (
    <motion.li style={calm ? undefined : { opacity }} className="group/nom lg:last:text-right">
      <p className="text-lg text-primary-950/75 lg:text-xl">{item.year}</p>
      <h3 className="mt-1 font-hyundai-head text-[clamp(2.75rem,5vw,4.75rem)] font-medium leading-none tracking-[-0.04em] text-primary-950">
        {item.name}
      </h3>
      <p className="mt-4 max-w-[30ch] lg:group-last/nom:ml-auto leading-relaxed text-neutral-700 lg:text-lg">{item.text}</p>
    </motion.li>
  );
}

export default function HistoireAccueil() {
  const ref = useRef<HTMLDivElement>(null);
  const calm = useCalm();
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start 0.85", "end 0.6"] });
  const years = Array.from({ length: new Date().getFullYear() - START + 1 }, (_, i) => START + i);
  const at = (year: number) => 0.04 + ((year - START) / years.length) * 0.84;

  return (
    <section className="bg-white py-20 lg:py-36">
      <div className="mx-auto max-w-[1400px] px-6 lg:px-10">
        <div className="flex flex-wrap items-end justify-between gap-x-10 gap-y-5">
          <h2 className="titre max-w-[14ch] text-primary-950">Trois noms, une même organisation</h2>
          <Link href="/la-feg?tab=histoire" className="lien text-primary-950">
            Parcourir toute l’histoire
          </Link>
        </div>

        <div ref={ref}>
          {/* Un point par année depuis la création. */}
          <div aria-hidden="true" className="mt-12 flex items-center justify-between lg:mt-20" suppressHydrationWarning>
            {years.map((y) => (
              <Year key={y} year={y} at={at(y)} progress={scrollYProgress} calm={calm} />
            ))}
          </div>

          <ol className="mt-10 grid gap-10 lg:mt-12 lg:grid-cols-[28%_1fr_auto] lg:gap-0">
            {names.map((n) => (
              <Name key={n.year} item={n} at={at(n.year)} progress={scrollYProgress} calm={calm} />
            ))}
          </ol>
        </div>
      </div>
    </section>
  );
}
