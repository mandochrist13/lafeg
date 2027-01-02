"use client";

import { motion, useScroll, useSpring, useTransform } from "framer-motion";
import { useRef, type ReactNode } from "react";

// Décalages réduits sur téléphone, pour ne pas sortir de l'écran.
const echelle = () => (typeof window !== "undefined" && window.innerWidth < 768 ? 0.4 : 1);

/**
 * Élément qui arrive décalé (en pixels) et rejoint sa place au défilement.
 * Plusieurs éléments superposés avec des décalages différents donnent de la
 * profondeur, comme sur la carte du président.
 */
export default function Decale({ x = 0, y = 0, className = "", children }: { x?: number; y?: number; className?: string; children: ReactNode }) {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "start 0.45"] });
  const reste = useSpring(useTransform(scrollYProgress, [0, 1], [1, 0]), { stiffness: 90, damping: 22 });
  const dx = useTransform(reste, (r) => r * x * echelle());
  const dy = useTransform(reste, (r) => r * y * echelle());

  // La classe annule le décalage si le visiteur a réduit les animations.
  return (
    <motion.div ref={ref} className={`motion-reduce:!transform-none ${className}`} style={{ x: dx, y: dy }}>
      {children}
    </motion.div>
  );
}
