"use client";

import Link from "next/link";
import { useState } from "react";
import DotField from "./dot-field";

export default function AdhesionAccueil() {
  const [pulse, setPulse] = useState(0);
  const send = () => setPulse((n) => n + 1);

  return (
    <section className="overflow-hidden bg-primary-950 text-white">
      <div className="mx-auto grid max-w-[1400px] items-center gap-4 px-6 py-20 lg:grid-cols-12 lg:gap-10 lg:px-10 lg:py-28">
        <div className="relative z-10 lg:col-span-6">
          <h2 className="font-hyundai-head text-[clamp(2.75rem,6vw,5.75rem)] font-medium leading-[0.98] tracking-[-0.035em]">
            Ajoutez votre point à la carte
          </h2>
          <p className="mt-6 max-w-[46ch] text-base leading-relaxed text-white/80 lg:mt-8 lg:text-lg">
            L’adhésion est ouverte aux entreprises de toute taille et de toute forme juridique. La cotisation annuelle dépend
            de la taille et du chiffre d’affaires de votre entreprise.
          </p>
          <div className="mt-8 flex flex-wrap items-center gap-x-7 gap-y-4 lg:mt-10">
            <Link href="/devenir-membre" onPointerEnter={send} onFocus={send} className="bouton-clair">
              Adhérer à la FEG
            </Link>
            <Link href="/contact" className="lien">
              Poser une question
            </Link>
          </div>
        </div>
        <div className="relative aspect-square w-full lg:col-span-6">
          <DotField mode="adhesion" pulse={pulse} className="absolute inset-0 h-full w-full" />
        </div>
      </div>
    </section>
  );
}
