"use client";

import { motion, useMotionTemplate, useMotionValue, useReducedMotion, useScroll, useSpring, useTransform } from "framer-motion";
import Image from "next/image";
import { useRef, type PointerEvent } from "react";

const RESSORT = { stiffness: 120, damping: 20, mass: 0.6 };

// Trois plans superposés : le fond vert, le portrait détouré qui dépasse du
// cadre, puis la plaque du nom. Ils se décalent avec la souris et au défilement.
export default function CartePresident() {
  const scene = useRef<HTMLDivElement>(null);
  const calme = useReducedMotion();
  const { scrollYProgress } = useScroll({ target: scene, offset: ["start end", "end start"] });

  // Position de la souris sur la carte, de -1 à 1.
  const sourisX = useMotionValue(0);
  const sourisY = useMotionValue(0);

  const entree = useTransform(scrollYProgress, [0.05, 0.42], [1, 0], { clamp: true });
  const sortie = useTransform(scrollYProgress, [0.58, 1], [0, 1], { clamp: true });

  const x = useSpring(sourisX, RESSORT);
  const y = useSpring(sourisY, RESSORT);
  const e = useSpring(entree, { stiffness: 90, damping: 22 });
  const s = useSpring(sortie, { stiffness: 90, damping: 22 });

  const rotateY = useTransform(() => x.get() * 11 - e.get() * 26 + s.get() * 10);
  const rotateX = useTransform(() => y.get() * -8 + e.get() * 8);
  const portraitX = useTransform(() => `${x.get() * 2.6 - e.get() * 3}%`);
  const portraitY = useTransform(() => `${y.get() * 1.4 + e.get() * 24}%`);
  const motifX = useTransform(() => `${x.get() * -4 + e.get() * 8}%`);
  const motifY = useTransform(() => `${y.get() * -3}%`);
  const ombreX = useTransform(() => x.get() * -26 + e.get() * 30);
  const lumiereX = useTransform(() => 50 + x.get() * 45);
  const lumiereY = useTransform(() => 30 + y.get() * 40);
  const lumiere = useMotionTemplate`radial-gradient(circle at ${lumiereX}% ${lumiereY}%, rgb(220 218 164 / 0.38), transparent 58%)`;

  const suivre = (ev: PointerEvent<HTMLDivElement>) => {
    if (ev.pointerType !== "mouse" || calme) return;
    const r = ev.currentTarget.getBoundingClientRect();
    sourisX.set(((ev.clientX - r.left) / r.width) * 2 - 1);
    sourisY.set(((ev.clientY - r.top) / r.height) * 2 - 1);
  };
  const lacher = () => {
    sourisX.set(0);
    sourisY.set(0);
  };

  return (
    <div ref={scene} className="mx-auto w-full max-w-[560px] pb-8 pt-[13%] [perspective:1100px]" onPointerMove={suivre} onPointerLeave={lacher}>
      <motion.figure className="relative aspect-[1/0.9] [transform-style:preserve-3d]" style={calme ? undefined : { rotateX, rotateY }}>
        <motion.div
          aria-hidden="true"
          className="absolute inset-x-[8%] bottom-[-5%] top-[30%] rounded-full bg-primary-950/35 blur-2xl [transform:translateZ(-60px)]"
          style={calme ? undefined : { x: ombreX, z: -60 }}
        />

        <div className="absolute inset-0 overflow-hidden rounded-2xl bg-primary-950">
          <motion.div className="absolute -inset-[6%]" style={calme ? undefined : { x: motifX, y: motifY }}>
            <Image src="/images/accueil/gabon-points.svg" alt="" fill className="object-contain opacity-40" />
          </motion.div>
          <motion.div className="absolute inset-0" style={calme ? undefined : { background: lumiere }} />
        </div>

        {/* Découpé sur les côtés et en bas, libre en haut : la tête sort du cadre. */}
        <div className="absolute inset-0 [clip-path:inset(-30%_0_0_0_round_0_0_16px_16px)]">
          <motion.div className="absolute -bottom-[3%] left-[-10%] w-[122%]" style={calme ? undefined : { x: portraitX, y: portraitY }}>
            <Image
              src="/images/accueil/president-detoure.webp"
              alt="Portrait d’Alain-Claude Kouakoua, président de la FEG"
              width={1048}
              height={871}
              sizes="(min-width: 1024px) 680px, 120vw"
              className="h-auto w-full drop-shadow-[0_10px_14px_rgba(0,0,0,0.28)]"
            />
          </motion.div>
        </div>

        <figcaption className="absolute -bottom-7 left-4 rounded-xl bg-white px-6 py-4 shadow-[0_20px_40px_-12px_rgba(6,61,33,0.45)] [transform:translateZ(70px)_scale(0.936)] sm:-left-5 sm:px-7 sm:py-5">
          <span className="block text-lg font-bold leading-tight text-primary-950 sm:text-xl">Alain-Claude Kouakoua</span>
          <span className="mt-1 block text-gray-600">Président de la FEG</span>
        </figcaption>
      </motion.figure>
    </div>
  );
}
