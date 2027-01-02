import Image from "next/image";
import Link from "next/link";

const missions = [
  { title: "Informer", text: "Émettre notre avis sur toute question à caractère économique et social." },
  { title: "Promouvoir", text: "Garantir la compétitivité et la croissance du tissu économique." },
  { title: "Participer", text: "Prendre part aux négociations avec les pouvoirs publics et les syndicats de travailleurs." },
  { title: "Défendre", text: "Représenter les entreprises adhérentes et défendre leurs intérêts." },
];

export default function Presentation() {
  return (
    <section className="bg-white py-16 lg:py-24">
      <div className="container mx-auto grid items-center gap-12 px-4 lg:grid-cols-12 lg:gap-16">
        <div className="lg:col-span-7">
          <h2 className="titre">La voix du secteur privé gabonais</h2>
          <p className="mt-5 max-w-2xl text-lg leading-relaxed text-gray-700">
            Depuis 1959, la fédération réunit des entreprises de toutes tailles et de tous secteurs. Ensemble, elles travaillent à
            améliorer le climat des affaires au Gabon.
          </p>
          <dl className="mt-10 grid gap-x-10 gap-y-7 sm:grid-cols-2">
            {missions.map((m) => (
              <div key={m.title} className="border-t border-gray-200 pt-5">
                <dt className="text-xl font-bold text-primary-950">{m.title}</dt>
                <dd className="mt-1.5 leading-relaxed text-gray-700">{m.text}</dd>
              </div>
            ))}
          </dl>
          <div className="mt-10 flex flex-wrap items-center gap-x-8 gap-y-5">
            <Link href="/la-feg?tab=services" className="bouton bouton-vert">
              Nos services
            </Link>
            <Link href="/la-feg?tab=histoire" className="lien">
              Notre histoire
            </Link>
          </div>
        </div>
        <Image
          src="/images/accueil/siege-odyssee.webp"
          alt="L’immeuble Odyssée, siège de la FEG à Libreville"
          width={1200}
          height={2133}
          sizes="(min-width: 1024px) 40vw, 100vw"
          className="aspect-[4/3] w-full rounded-xl object-cover object-[50%_22%] lg:col-span-5 lg:aspect-[4/5]"
        />
      </div>
    </section>
  );
}
