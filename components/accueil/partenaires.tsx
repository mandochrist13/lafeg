import Image from "next/image";

const partners = [
  { name: "Organisation internationale du Travail", logo: "/partners/oit.png", w: 178, h: 60 },
  { name: "Organisation internationale des employeurs", logo: "/partners/ioe.png", w: 100, h: 77 },
  { name: "Union des patronats d’Afrique centrale", logo: "/images/accueil/unipace.png", w: 146, h: 56 },
  { name: "Alliance des patronats francophones", logo: "/partners/alliance_patronat_francophone.png", w: 182, h: 56 },
  { name: "MEDEF", logo: "/partners/medef.png", w: 107, h: 84 },
  { name: "CGEM", logo: "/partners/cgem.png", w: 116, h: 96 },
  { name: "Conseil français des investisseurs en Afrique", logo: "/partners/cian.png", w: 182, h: 56 },
];

export default function Partenaires() {
  return (
    <section className="bg-white pb-16 lg:pb-24">
      <div className="container mx-auto px-4">
        <h2 className="titre">Nos partenaires</h2>
        <ul className="mt-10 grid grid-cols-2 items-center gap-x-8 gap-y-10 sm:grid-cols-4 lg:flex lg:justify-between">
          {partners.map((p) => (
            <li key={p.name}>
              <Image src={p.logo} alt={p.name} width={p.w} height={p.h} className="h-auto max-h-16 w-auto max-w-[138px] object-contain opacity-75 grayscale" />
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
