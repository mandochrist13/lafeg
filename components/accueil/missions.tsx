import Image from "next/image";
import Link from "next/link";

const missions = [
  { title: "Informer", text: "Émettre notre avis sur toute question à caractère économique et social." },
  { title: "Promouvoir", text: "Garantir la compétitivité et la croissance du tissu économique." },
  { title: "Participer", text: "Prendre part aux négociations avec les pouvoirs publics et les syndicats de travailleurs." },
  { title: "Défendre", text: "Représenter les entreprises adhérentes et défendre leurs intérêts." },
];

export default function Missions() {
  return (
    <section className="bg-white py-16 lg:py-24">
      <div className="container mx-auto grid items-center gap-10 px-4 lg:grid-cols-2 lg:gap-16">
        <div className="lg:order-2">
          <Image
            src="/images/hero-business-gabon.jpg"
            alt="Deux collègues se félicitent autour d’une table de travail"
            width={1920}
            height={1080}
            sizes="(min-width: 1024px) 50vw, 100vw"
            className="aspect-[4/3] w-full rounded-xl object-cover"
          />
        </div>
        <div>
          <h2 className="titre">Améliorer le climat des affaires au Gabon</h2>
          <dl className="mt-8 grid gap-x-10 gap-y-7 sm:grid-cols-2">
            {missions.map((m) => (
              <div key={m.title}>
                <dt className="text-xl font-bold text-primary-950">{m.title}</dt>
                <dd className="mt-1.5 leading-relaxed text-gray-700">{m.text}</dd>
              </div>
            ))}
          </dl>
          <Link href="/la-feg?tab=services" className="lien mt-9">
            Découvrir nos services
          </Link>
        </div>
      </div>
    </section>
  );
}
