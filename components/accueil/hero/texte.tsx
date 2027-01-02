"use client";

import { AnimatePresence, motion } from "framer-motion";
import Link from "next/link";
import { Titre, type Carrousel } from "./commun";

export default function Texte({ carrousel, titre, texte, bouton }: { carrousel: Carrousel; titre: string; texte: string; bouton: string }) {
  const { slide } = carrousel;
  return (
    <AnimatePresence mode="wait" initial={false}>
      <motion.div key={slide.nom} exit={{ opacity: 0, y: -14 }} transition={{ duration: 0.22, ease: "easeIn" }}>
        <h1 className={`font-bold tracking-tight text-balance ${titre}`}>
          <Titre>{slide.titre}</Titre>
        </h1>
        <div className="hero-suite">
          <p className={`leading-relaxed ${texte}`}>{slide.texte}</p>
          <Link href={slide.href} className={`bouton pointer-events-auto ${bouton}`}>
            {slide.bouton}
          </Link>
        </div>
      </motion.div>
    </AnimatePresence>
  );
}
