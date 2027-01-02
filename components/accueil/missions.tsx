import Image from "next/image";
import Decale from "./decale";
import { Info, Megaphone, Shield, Users } from "lucide-react";

const missions = [
  {
    icon: Info,
    title: "Informer",
    text: "Émettre notre avis sur toute question à caractère économique et social.",
    image: "/images/informer.jpg",
    position: "object-center saturate-[0.35]",
  },
  {
    icon: Megaphone,
    title: "Promouvoir",
    text: "Assurer et veiller à garantir la compétitivité et la croissance du tissu économique.",
    image: "/images/promouvoir.jpg",
    position: "object-[50%_25%]",
  },
  {
    icon: Users,
    title: "Participer",
    text: "Participer à toutes les négociations avec les pouvoirs publics et les syndicats de travailleurs.",
    image: "/images/participer.jpg",
    position: "object-center",
  },
  {
    icon: Shield,
    title: "Défendre",
    text: "Défendre les intérêts des entreprises adhérentes et les représenter.",
    image: "/images/défendre.jpg",
    position: "object-center saturate-[0.15]",
  },
];

export default function Missions() {
  return (
    <section className="overflow-x-clip bg-white py-16 lg:py-24">
      <div className="container mx-auto px-4">
        <h2 className="titre max-w-3xl">L’amélioration du climat des affaires au Gabon pour le secteur privé</h2>
        <ul className="mt-10 grid gap-12 sm:grid-cols-2 sm:gap-x-8 sm:pb-20 lg:gap-x-12 lg:gap-y-16">
          {missions.map((m, i) => {
            const droite = i % 2 === 1;
            return (
              <li key={m.title} className={droite ? "sm:translate-y-20" : ""}>
                <div className="relative h-56 overflow-hidden rounded-2xl lg:h-72">
                  <Image src={m.image} alt="" fill sizes="(min-width: 640px) 50vw, 100vw" className={`object-cover ${m.position}`} />
                </div>
                <Decale
                  x={droite ? 50 : -50}
                  y={60}
                  className={`relative -mt-16 flex gap-5 rounded-xl bg-white p-6 shadow-[0_24px_48px_-16px_rgba(6,61,33,0.35)] lg:p-7 ${
                    droite ? "ml-4 mr-8 lg:-ml-5 lg:mr-20" : "ml-8 mr-4 lg:ml-20 lg:mr-4"
                  }`}
                >
                  <m.icon aria-hidden="true" size={30} strokeWidth={1.5} className="mt-0.5 shrink-0 text-primary-800" />
                  <div>
                    <h3 className="text-xl font-bold text-primary-950 lg:text-2xl">{m.title}</h3>
                    <p className="mt-1.5 leading-relaxed text-gray-700">{m.text}</p>
                  </div>
                </Decale>
              </li>
            );
          })}
        </ul>
      </div>
    </section>
  );
}
