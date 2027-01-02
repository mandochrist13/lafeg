"use client";

import Image from "next/image";
import Link from "next/link";
import { useRef } from "react";
import { motion, useScroll, useTransform, type MotionValue } from "framer-motion";
import { useCalm } from "./use-calm";

const quote =
  "L’histoire économique d’un pays ne s’écrit pas dans les administrations. Elle s’écrit sur le terrain, dans la sueur des ateliers et le risque des entrepreneurs.";
const words = quote.split(" ");

function Word({ children, range, progress }: { children: string; range: [number, number]; progress: MotionValue<number> }) {
  const opacity = useTransform(progress, range, [0.22, 1]);
  return <motion.span style={{ opacity }}>{children} </motion.span>;
}

export default function PresidentAccueil() {
  const ref = useRef<HTMLQuoteElement>(null);
  const photo = useRef<HTMLDivElement>(null);
  const calm = useCalm();
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start 0.85", "end 0.5"] });
  const { scrollYProgress: reveal } = useScroll({ target: photo, offset: ["start end", "start 0.35"] });
  const clip = useTransform(reveal, [0, 1], calm ? ["inset(0% 0% 0% 0%)", "inset(0% 0% 0% 0%)"] : ["inset(0% 38% 0% 0%)", "inset(0% 0% 0% 0%)"]);
  const scale = useTransform(reveal, [0, 1], calm ? [1, 1] : [1.14, 1]);

  return (
    <section className="bg-olive-100 text-primary-950">
      <div className="grid lg:grid-cols-12">
        <div ref={photo} className="lg:col-span-6">
          <motion.div style={{ clipPath: clip }} className="relative aspect-[4/3] overflow-hidden lg:aspect-auto lg:h-full lg:min-h-[760px]">
            <motion.div style={{ scale }} className="absolute inset-0">
              <Image
                src="/images/accueil/president-bureau.webp"
                alt="Alain-Claude Kouakoua debout dans son bureau de la FEG"
                fill
                sizes="(min-width: 1024px) 50vw, 100vw"
                className="object-cover object-[44%_50%]"
              />
            </motion.div>
          </motion.div>
        </div>

        <figure className="flex flex-col justify-center px-6 py-16 lg:col-span-6 lg:py-28 lg:pl-20 lg:pr-[max(40px,calc((100vw-1320px)/2))]">
          <blockquote
            ref={ref}
            className="font-hyundai-head text-[clamp(1.75rem,3.1vw,3rem)] font-medium leading-[1.16] tracking-[-0.02em]"
          >
            {calm
              ? quote
              : words.map((w, i) => (
                  <Word key={i} progress={scrollYProgress} range={[i / words.length, (i + 1) / words.length]}>
                    {w}
                  </Word>
                ))}
          </blockquote>
          <figcaption className="mt-10 lg:mt-14">
            <p className="text-lg font-bold">Alain-Claude Kouakoua</p>
            <p className="mt-1 text-primary-950/75">Président de la FEG, fondateur du groupe ACK</p>
            <Link href="/la-feg?tab=presidence" className="lien mt-6 inline-block">
              Lire sa biographie
            </Link>
          </figcaption>
        </figure>
      </div>
    </section>
  );
}
