"use client";

import { useRef } from "react";
import { Fleches, Photos, suivreSouris, useCarrousel } from "./commun";
import Texte from "./texte";

/** Proposition A : photo sans aucun voile, le texte est posé sur une découpe blanche. */
export default function Encoche() {
  const scene = useRef<HTMLElement>(null);
  const cadre = useRef<HTMLDivElement>(null);
  const places = useRef<HTMLUListElement>(null);
  const carrousel = useCarrousel(scene);

  return (
    <section
      ref={scene}
      aria-roledescription="carrousel"
      aria-label="À la une"
      className="relative isolate touch-pan-y overflow-x-clip bg-white pb-4 lg:pb-12"
      {...carrousel.toucher}
      {...suivreSouris}
    >
      <div ref={cadre} className="relative h-[44svh] min-h-[320px] lg:h-[clamp(500px,100svh-250px,760px)]">
        <Photos carrousel={carrousel} cadre={cadre} places={places} />
        <div className="container pointer-events-none absolute inset-x-0 bottom-0 mx-auto px-4">
          <ul ref={places} aria-hidden="true" className="absolute -bottom-10 right-4 flex items-end gap-3 md:gap-4 lg:-bottom-12">
            <li className="h-28 w-24 md:h-44 md:w-32 lg:h-[clamp(190px,28svh,280px)] lg:w-auto lg:aspect-[7/10]" />
            <li className="mb-6 h-28 w-24 md:mb-10 md:h-44 md:w-32 lg:mb-12 lg:h-[clamp(190px,28svh,280px)] lg:w-auto lg:aspect-[7/10]" />
          </ul>
        </div>
      </div>
      <div className="container pointer-events-none relative z-[5] mx-auto px-4 pt-20 lg:absolute lg:inset-x-0 lg:bottom-0 lg:pt-0">
        <div className="relative text-primary-950 lg:bg-white lg:max-w-[600px] lg:rounded-tr-[32px] lg:pb-4 lg:pr-12 lg:pt-12 lg:before:absolute lg:before:inset-y-0 lg:before:right-full lg:before:w-[50vw] lg:before:bg-white">
          <Texte
            carrousel={carrousel}
            titre="text-[2.2rem] leading-[1.08] md:text-5xl md:leading-[1.06]"
            texte="mt-5 max-w-lg text-base text-gray-700 md:text-lg"
            bouton="bouton-vert mt-7"
          />
          <div className="pointer-events-auto absolute -top-16 left-0 lg:bottom-5 lg:left-auto lg:right-12 lg:top-auto">
            <Fleches carrousel={carrousel} className="border-gray-300 bg-white text-primary-950 hover:border-primary-950 hover:bg-primary-950 hover:text-white" />
          </div>
        </div>
      </div>
    </section>
  );
}
