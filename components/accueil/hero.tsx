"use client";

import Image from "next/image";
import Link from "next/link";
import { useEffect, useState } from "react";

const slides = [
  {
    short: "La FEG",
    title: "Ensemble, faisons grandir les entreprises du Gabon",
    text: "La FEG représente, informe et accompagne plus de 1 100 entreprises gabonaises, de la PME au grand groupe.",
    image: "/images/hero-formation.jpg",
    position: "object-[60%_30%]",
    href: "/la-feg?tab=a-propos",
    cta: "Découvrir la FEG",
  },
  {
    short: "Événements et rencontres",
    title: "Des rencontres qui font avancer les affaires",
    text: "Assemblées générales, forums et salons : des moments pour échanger avec des décideurs et trouver des partenaires.",
    image: "/images/hero-networking.jpg",
    position: "object-center",
    href: "/activite/evenements",
    cta: "Voir les événements",
  },
  {
    short: "Devenir membre",
    title: "Rejoignez le patronat gabonais",
    text: "Faites entendre votre voix et profitez des formations, des informations et du réseau de la FEG.",
    image: "/images/hero-member.jpg",
    position: "object-center",
    href: "/devenir-membre",
    cta: "Devenir membre",
  },
];

export default function Hero() {
  const [current, setCurrent] = useState(0);
  const [paused, setPaused] = useState(false);

  // Fondu lent toutes les 7 secondes, arrêté au survol, au clavier ou si le
  // visiteur a demandé moins d'animations.
  useEffect(() => {
    if (paused || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const timer = setTimeout(() => setCurrent((c) => (c + 1) % slides.length), 7000);
    return () => clearTimeout(timer);
  }, [current, paused]);

  const slide = slides[current];

  return (
    <section
      className="relative overflow-hidden bg-primary-950"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      onFocus={() => setPaused(true)}
      onBlur={() => setPaused(false)}
    >
      {slides.map((s, i) => (
        <Image
          key={s.image}
          src={s.image}
          alt=""
          fill
          priority={i === 0}
          sizes="100vw"
          className={`object-cover transition-opacity duration-1000 ${s.position} ${i === current ? "opacity-100" : "opacity-0"}`}
        />
      ))}
      <div className="absolute inset-0 bg-gradient-to-t from-primary-950/90 via-primary-950/55 to-primary-950/10 md:bg-gradient-to-r md:from-primary-950/90 md:via-primary-950/55 md:to-transparent" />

      <div className="container relative mx-auto flex min-h-[560px] flex-col justify-end px-4 pb-10 pt-40 md:min-h-[620px] md:justify-center md:py-20 xl:min-h-[660px]">
        <div className="max-w-2xl text-white">
          <h1 className="text-4xl font-bold leading-[1.12] tracking-tight text-balance md:text-5xl xl:text-[3.5rem]">{slide.title}</h1>
          <p className="mt-5 max-w-xl text-lg leading-relaxed text-white/90">{slide.text}</p>
          <Link href={slide.href} className="bouton bouton-kaki mt-8">
            {slide.cta}
          </Link>
        </div>

        <ul className="mt-10 flex gap-3 md:absolute md:bottom-10 md:right-4 md:mt-0 md:gap-4">
          {slides.map((s, i) => (
            <li key={s.short}>
              <button
                type="button"
                onClick={() => setCurrent(i)}
                aria-label={`Afficher : ${s.short}`}
                aria-current={i === current}
                className={`relative block h-1.5 w-10 overflow-hidden rounded-full transition-colors md:h-24 md:w-36 md:rounded-lg md:border-2 ${
                  i === current ? "bg-white md:border-white" : "bg-white/40 md:border-transparent md:hover:border-white/60"
                }`}
              >
                <Image src={s.image} alt="" fill sizes="144px" className={`hidden object-cover md:block ${s.position}`} />
                <span className="absolute inset-0 hidden items-end bg-gradient-to-t from-primary-950/85 to-transparent p-2.5 text-left text-sm font-medium leading-tight text-white md:flex">
                  {s.short}
                </span>
              </button>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
