import Image from "next/image";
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
    position: "object-center saturate-[0.35]",
  },
];

export default function Missions() {
  return (
    <section className="bg-white py-16 lg:py-24">
      <div className="container mx-auto px-4">
        <h2 className="titre max-w-3xl">L’amélioration du climat des affaires au Gabon pour le secteur privé</h2>
        <ul className="mt-10 grid gap-6 sm:grid-cols-2">
          {missions.map((m) => (
            <li key={m.title} className="group relative h-72 overflow-hidden rounded-xl bg-primary-950 lg:h-80">
              <Image
                src={m.image}
                alt=""
                fill
                sizes="(min-width: 640px) 50vw, 100vw"
                className={`object-cover transition-transform duration-700 motion-safe:group-hover:scale-105 ${m.position}`}
              />
              <div className="absolute inset-0 bg-primary-950/35" />
              <div className="absolute inset-0 bg-gradient-to-t from-primary-950 via-primary-950/60 to-transparent" />
              <div className="relative flex h-full flex-col justify-between p-6 text-white lg:p-8">
                <span className="flex h-14 w-14 items-center justify-center rounded-full bg-white text-primary-950">
                  <m.icon aria-hidden="true" size={26} strokeWidth={1.75} />
                </span>
                <div>
                  <h3 className="text-2xl font-bold">{m.title}</h3>
                  <p className="mt-2 max-w-md leading-relaxed">{m.text}</p>
                </div>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
