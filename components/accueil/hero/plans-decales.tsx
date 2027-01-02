"use client";

import { motion, useReducedMotion } from "framer-motion";
import Image from "next/image";
import { useRef } from "react";
import { Fleches, slides, suivreSouris, useCarrousel } from "./commun";
import Texte from "./texte";

const PLANS = [
  { x: "0%", scale: 1, rotate: 0, opacity: 1, zIndex: 30 },
  { x: "24%", scale: 0.84, rotate: 0, opacity: 1, zIndex: 20 },
  { x: "43%", scale: 0.69, rotate: 0, opacity: 1, zIndex: 10 },
  { x: "54%", scale: 0.56, rotate: 0, opacity: 0, zIndex: 0 },
];
const SORTIE = { x: "-26%", scale: 0.95, rotate: -4, opacity: 0, zIndex: 40 };

/** Proposition C : fond clair et photos superposées, comme la carte du président. */
export default function PlansDecales() {
  const scene = useRef<HTMLElement>(null);
  const carrousel = useCarrousel(scene);
  const calme = useReducedMotion();
  const { file, slide } = carrousel;

  return (
    <section
      ref={scene}
      aria-roledescription="carrousel"
      aria-label="À la une"
      className="relative isolate touch-pan-y overflow-hidden bg-white"
      {...carrousel.toucher}
      {...suivreSouris}
    >
      <div className="container mx-auto grid items-center gap-12 px-4 pb-14 pt-6 lg:min-h-[clamp(540px,100svh-220px,780px)] lg:grid-cols-[minmax(0,1fr)_minmax(0,1.15fr)] lg:gap-16 lg:py-10">
        <div className="order-2 text-primary-950 lg:order-1">
          <Texte
            carrousel={carrousel}
            titre="text-[2.2rem] leading-[1.08] md:text-5xl md:leading-[1.05] xl:text-[3.75rem]"
            texte="mt-5 max-w-lg text-base text-gray-700 md:text-lg"
            bouton="bouton-vert mt-7"
          />
        </div>

        <div className="relative order-1 h-[clamp(300px,42svh,420px)] lg:order-2 lg:h-[clamp(430px,62svh,620px)]">
          <div className="hero-plan absolute -inset-y-[6%] -left-[12%] w-[75%] [--loin:14px]">
            <Image src="/images/accueil/gabon-points.svg" alt="" fill className="object-contain opacity-60" />
          </div>
          <div className="hero-plan absolute inset-y-0 left-0 w-[78%] [--loin:-10px]">
            {slides.map((s, i) => {
              const rang = file.indexOf(i);
              const sort = rang === file.length - 1 && !carrousel.retour;
              return (
                <motion.button
                  key={s.nom}
                  type="button"
                  aria-label={`Afficher : ${s.nom}`}
                  aria-hidden={rang === 0 || rang > 2}
                  tabIndex={rang === 1 || rang === 2 ? 0 : -1}
                  onClick={() => rang > 0 && rang < 3 && carrousel.choisir(rang)}
                  initial={false}
                  animate={sort ? SORTIE : PLANS[Math.min(rang, 3)]}
                  transition={{ duration: calme ? 0 : 0.95, ease: [0.6, 0, 0.15, 1], zIndex: { duration: 0 } }}
                  className={`absolute inset-0 overflow-hidden rounded-2xl shadow-[0_28px_56px_-24px_rgba(0,0,0,0.45)] ${rang === 0 ? "cursor-default" : rang > 2 ? "pointer-events-none" : ""}`}
                >
                  <Image
                    src={s.image}
                    alt=""
                    fill
                    preload={i === 0}
                    sizes="(min-width: 1024px) 45vw, 82vw"
                    className="object-cover saturate-[0.85]"
                    style={{ objectPosition: `${s.foyer[0] * 100}% ${s.foyer[1] * 100}%` }}
                  />
                  <span className={`absolute inset-0 bg-white transition-opacity duration-700 ${rang === 1 ? "opacity-15" : rang === 2 ? "opacity-30" : "opacity-0"}`} />
                </motion.button>
              );
            })}
          </div>
          <div className="hero-plan absolute -bottom-6 left-4 z-50 flex items-center gap-6 rounded-xl bg-white py-3 pl-6 pr-3 shadow-[0_20px_40px_-12px_rgba(6,61,33,0.4)] [--loin:-12px] lg:-left-8">
            <p className="min-w-[7.5rem] text-lg font-bold text-primary-950">{slide.nom}</p>
            <Fleches carrousel={carrousel} className="border-gray-300 text-primary-950 hover:border-primary-950 hover:bg-primary-950 hover:text-white" />
          </div>
        </div>
      </div>
    </section>
  );
}
