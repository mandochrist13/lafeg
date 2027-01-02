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

export default function PartenairesAccueil() {
  return (
    <section className="bg-white py-16 lg:py-24">
      <div className="mx-auto max-w-[1400px] px-6 lg:px-10">
        <h2 className="font-hyundai-head text-2xl font-medium tracking-[-0.015em] text-primary-950 lg:text-[2rem]">
          Nos partenaires internationaux
        </h2>
        <ul className="mt-10 grid grid-cols-2 items-center gap-x-8 gap-y-10 sm:grid-cols-4 lg:flex lg:justify-between lg:gap-8">
          {partners.map((p) => (
            <li key={p.name} className="flex justify-center sm:justify-start">
              <Image src={p.logo} alt={p.name} width={p.w} height={p.h} className="h-auto max-h-16 w-auto max-w-[138px] object-contain" />
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
