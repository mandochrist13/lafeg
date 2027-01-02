"use client";

import Image from "next/image";
import { useRef, useState } from "react";
import { AnimatePresence, motion, useScroll, useTransform } from "framer-motion";
import { useCalm } from "./use-calm";

const services = [
  {
    verb: "Défendre",
    text: "La FEG porte la voix des entreprises auprès de l’État, quelles que soient leur taille et leur forme juridique. Ses mandataires siègent en leur nom dans les institutions nationales et internationales.",
  },
  {
    verb: "Informer",
    text: "Une veille sur les réformes législatives, réglementaires et économiques, avec des circulaires et une newsletter envoyées aux membres.",
  },
  {
    verb: "Former",
    text: "Des cycles de formation menés avec l’Executive Club, l’Institut gabonais des administrateurs et le Centre d’arbitrage, et un accompagnement dédié aux start-up et au secteur informel.",
  },
  {
    verb: "Mettre en relation",
    text: "Assemblées générales, forums et salons pour rencontrer clients et partenaires. Les membres profitent aussi de tarifs négociés.",
  },
  {
    verb: "Arbitrer",
    text: "Un cadre amiable, volontaire et confidentiel pour régler un différend entre membres ou avec un tiers.",
  },
];

export default function ServicesAccueil() {
  const [open, setOpen] = useState(0);
  const photo = useRef<HTMLDivElement>(null);
  const calm = useCalm();
  const { scrollYProgress } = useScroll({ target: photo, offset: ["start end", "end start"] });
  const y = useTransform(scrollYProgress, [0, 1], calm ? ["0%", "0%"] : ["-9%", "9%"]);

  return (
    <section id="services" className="scroll-mt-16 bg-white py-20 lg:py-36">
      <div className="mx-auto grid max-w-[1400px] gap-12 px-6 lg:grid-cols-12 lg:gap-10 lg:px-10">
        <div className="order-2 lg:order-1 lg:col-span-5">
          <figure className="lg:sticky lg:top-24">
            <div ref={photo} className="relative aspect-[4/5] overflow-hidden bg-olive-100 lg:aspect-auto lg:h-[min(76svh,720px)]">
              <motion.div style={{ y }} className="absolute inset-x-0 -inset-y-[10%]">
                <Image
                  src="/images/accueil/siege-odyssee.webp"
                  alt="Façade de l’immeuble Odyssée, siège de la FEG à Libreville"
                  fill
                  sizes="(min-width: 1024px) 40vw, 100vw"
                  className="object-cover object-[50%_22%]"
                />
              </motion.div>
            </div>
            <figcaption className="mt-3 text-sm text-neutral-500">
              L’immeuble Odyssée, siège de la FEG, boulevard de l’Indépendance à Libreville.
            </figcaption>
          </figure>
        </div>

        <div className="order-1 lg:order-2 lg:col-span-6 lg:col-start-7">
          <h2 className="titre max-w-[16ch] text-primary-950">Ce que la FEG fait pour votre entreprise</h2>

          <ul className="mt-10 border-b border-primary-950/15 lg:mt-16">
            {services.map((s, i) => {
              const active = open === i;
              return (
                <li key={s.verb} className="border-t border-primary-950/15">
                  <h3>
                    <button
                      type="button"
                      aria-expanded={active}
                      aria-controls={`service-${i}`}
                      onClick={() => setOpen(active ? -1 : i)}
                      className="group flex w-full items-center justify-between gap-6 py-5 text-left text-primary-950 lg:py-6"
                    >
                      <span
                        className={`font-hyundai-head text-[clamp(1.75rem,3.4vw,3rem)] font-medium leading-none tracking-[-0.025em] transition-transform duration-500 ease-sortie ${
                          active ? "" : "group-hover:translate-x-3"
                        }`}
                      >
                        {s.verb}
                      </span>
                      <span aria-hidden="true" className="relative h-5 w-5 shrink-0">
                        <span className="absolute inset-x-0 top-1/2 h-0.5 -translate-y-1/2 bg-current" />
                        <span
                          className={`absolute inset-x-0 top-1/2 h-0.5 -translate-y-1/2 bg-current transition-transform duration-500 ease-sortie ${
                            active ? "rotate-0" : "rotate-90"
                          }`}
                        />
                      </span>
                    </button>
                  </h3>
                  <AnimatePresence initial={false}>
                    {active && (
                      <motion.div
                        id={`service-${i}`}
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: calm ? 0 : 0.45, ease: [0.22, 1, 0.36, 1] }}
                        className="overflow-hidden"
                      >
                        <p className="max-w-[54ch] pb-8 text-base leading-relaxed text-neutral-700 lg:text-lg">{s.text}</p>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </li>
              );
            })}
          </ul>
        </div>
      </div>
    </section>
  );
}
