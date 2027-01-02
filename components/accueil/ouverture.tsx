"use client";

import Link from "next/link";
import { useRef, type ReactNode } from "react";
import { motion, useScroll, useTransform, type MotionValue } from "framer-motion";
import DotField from "./dot-field";

const figures = [
  { value: "80 %", text: "du PIB gabonais est produit par les entreprises membres." },
  { value: "90 %", text: "de la main-d’œuvre formelle du pays est employée par nos membres." },
  { value: "18", text: "secteurs d’activité réunis dans une seule organisation." },
];

function Scene({ at, progress, children }: { at: number; progress: MotionValue<number>; children: ReactNode }) {
  const last = at === figures.length;
  const opacity = useTransform(
    progress,
    [at - 0.44, at - 0.2, at + 0.26, at + 0.5],
    [at === 0 ? 1 : 0, 1, 1, last ? 1 : 0],
  );
  const y = useTransform(progress, [at - 0.44, at - 0.2, at + 0.26, at + 0.5], [at === 0 ? 0 : 48, 0, 0, last ? 0 : -48]);
  const visibility = useTransform(opacity, (o) => (o < 0.02 ? "hidden" : "visible"));
  return (
    <motion.div style={{ opacity, y, visibility }} className="absolute inset-0">
      {children}
    </motion.div>
  );
}

export default function Ouverture() {
  const ref = useRef<HTMLElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end end"] });
  const progress = useTransform(scrollYProgress, [0, 0.94], [0, figures.length], { clamp: true });

  return (
    <section ref={ref} data-entete="sombre" className="relative h-[380svh] bg-primary-950 text-white">
      <div className="sticky top-0 h-[100svh] overflow-hidden">
        <DotField mode="recit" progress={progress} className="absolute inset-0 h-full w-full" />

        <div className="pointer-events-none absolute inset-0 mx-auto max-w-[1400px]">
          <Scene at={0} progress={progress}>
            <div className="flex h-full flex-col justify-end px-6 pb-10 lg:justify-center lg:px-10 lg:pb-0 lg:pt-16">
              <h1 className="max-w-[11ch] font-hyundai-head text-[clamp(2.75rem,6.6vw,6.5rem)] font-medium leading-[0.98] tracking-[-0.035em]">
                La voix des entreprises du Gabon
              </h1>
              <p className="mt-5 max-w-[46ch] text-base leading-relaxed text-white/80 lg:mt-8 lg:text-lg">
                Depuis 1959, la Fédération des Entreprises du Gabon représente le secteur privé auprès de l’État, des
                syndicats et des institutions internationales.
              </p>
              <div className="pointer-events-auto mt-7 flex flex-wrap items-center gap-x-7 gap-y-4 lg:mt-10">
                <Link href="/devenir-membre" className="bouton-clair">
                  Adhérer à la FEG
                </Link>
                <Link href="#services" className="lien text-white">
                  Voir ce que nous faisons
                </Link>
              </div>
              <p className="mt-8 hidden max-w-[34ch] text-sm leading-relaxed text-bronze-light/80 lg:mt-14 lg:block">
                Sur la carte, chaque point est une entreprise adhérente. Elles sont plus de 1 100.
              </p>
            </div>
          </Scene>

          {figures.map((f, i) => (
            <Scene key={f.value} at={i + 1} progress={progress}>
              <div className="flex h-full flex-col justify-end px-6 pb-16 lg:grid lg:grid-cols-[auto_1fr] lg:content-start lg:items-end lg:justify-start lg:gap-x-12 lg:px-10 lg:pb-0 lg:pt-[max(112px,13svh)]">
                <p className="font-hyundai-head text-[clamp(6rem,19svh,13rem)] font-medium leading-[0.82] tracking-[-0.05em]">
                  {f.value}
                </p>
                <p className="mt-6 max-w-[25ch] font-hyundai-head text-2xl leading-snug text-white/90 lg:mt-0 lg:text-[2rem]">
                  {f.text}
                </p>
              </div>
            </Scene>
          ))}
        </div>
      </div>
    </section>
  );
}
