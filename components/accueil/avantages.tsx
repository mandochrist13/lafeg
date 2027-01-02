import Image from "next/image";

const avantages = [
  {
    title: "Un réseau solide",
    text: "Vous rejoignez plus de 1 100 entreprises qui produisent 80 % du PIB gabonais, et vous les rencontrez lors des forums et des assemblées.",
    image: "/images/participer.jpg",
    alt: "Des mains jointes en signe d’union",
  },
  {
    title: "Une voix qui compte",
    text: "La FEG porte vos préoccupations auprès de l’État, des syndicats et des institutions internationales.",
    image: "/images/hero-publications.jpg",
    alt: "Une réunion de travail autour de documents",
  },
  {
    title: "Un accompagnement concret",
    text: "Formations, veille économique et juridique, médiation en cas de différend : nos services sont là pour votre quotidien.",
    image: "/images/promouvoir.jpg",
    alt: "Une formatrice présente un graphique",
  },
];

export default function Avantages() {
  return (
    <section className="bg-olive-50 py-16 lg:py-24">
      <div className="container mx-auto px-4">
        <h2 className="titre">Pourquoi nous rejoindre</h2>
        <ul className="mt-10 grid gap-10 md:grid-cols-3 md:gap-8">
          {avantages.map((a) => (
            <li key={a.title}>
              <div className="relative aspect-[4/3] overflow-hidden rounded-xl">
                <Image src={a.image} alt={a.alt} fill sizes="(min-width: 768px) 33vw, 100vw" className="object-cover object-[50%_35%]" />
              </div>
              <h3 className="mt-5 text-xl font-bold text-primary-950">{a.title}</h3>
              <p className="mt-2 leading-relaxed text-gray-700">{a.text}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
