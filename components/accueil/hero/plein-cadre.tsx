"use client";

import { useRef } from "react";
import { Fleches, Photos, suivreSouris, useCarrousel } from "./commun";
import Texte from "./texte";

/** Proposition B : la photo occupe toute la bannière, dans ses vraies couleurs. */
export default function PleinCadre() {
  const scene = useRef<HTMLElement>(null);
  const places = useRef<HTMLUListElement>(null);
  const carrousel = useCarrousel(scene);

  return (
    <section
      ref={scene}
      aria-roledescription="carrousel"
      aria-label="À la une"
      className="relative isolate h-[clamp(620px,100svh-80px,760px)] touch-pan-y overflow-hidden bg-neutral-800 lg:h-[clamp(540px,100svh-220px,780px)]"
      {...carrousel.toucher}
      {...suivreSouris}
    >
      <Photos
        carrousel={carrousel}
        cadre={scene}
        places={places}
        voile="bg-gradient-to-t from-black/85 via-black/45 to-transparent lg:bg-gradient-to-r lg:from-black/75 lg:via-black/35 lg:via-40% lg:to-transparent lg:to-70%"
      />
      <div className="container pointer-events-none relative z-[5] mx-auto flex h-full flex-col justify-end gap-8 px-4 pb-8 lg:flex-row lg:items-end lg:justify-between lg:pb-14">
        <div className="max-w-xl text-white xl:max-w-2xl">
          <Texte
            carrousel={carrousel}
            titre="text-[2.2rem] leading-[1.08] md:text-5xl md:leading-[1.05] xl:text-[3.75rem]"
            texte="mt-5 max-w-lg text-base text-white/90 md:text-lg"
            bouton="bouton-kaki mt-7"
          />
        </div>
        <div className="flex items-end justify-between gap-5">
          <div className="pointer-events-auto order-2 lg:order-1">
            <Fleches carrousel={carrousel} className="border-white/60 text-white hover:bg-white hover:text-primary-950" />
          </div>
          <ul ref={places} aria-hidden="true" className="order-1 flex items-end gap-3 md:gap-4 lg:order-2">
            <li className="h-28 w-24 md:h-44 md:w-32 lg:h-[clamp(190px,28svh,280px)] lg:w-auto lg:aspect-[7/10]" />
            <li className="mb-6 h-24 w-20 md:mb-10 md:h-44 md:w-32 lg:h-[clamp(190px,28svh,280px)] lg:w-auto lg:aspect-[7/10]" />
          </ul>
        </div>
      </div>
    </section>
  );
}
