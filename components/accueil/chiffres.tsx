import Image from "next/image";
import Compteur from "./compteur";

const cartes = [
  { value: 1100, prefix: "+", label: "Membres actifs", image: "/images/Team5.jpg", position: "object-[50%_60%]", large: true },
  { value: new Date().getFullYear() - 1959, label: "Années d’existence", image: null },
  { value: 18, label: "Secteurs d’activité", image: "/images/secteur.jpg", position: "object-center" },
  { value: 11, label: "Présidents depuis notre création", image: "/images/Mr_KOUAKOUA.jpg", position: "object-[50%_32%]", wide: true },
];

export default function Chiffres() {
  return (
    <section className="relative overflow-hidden bg-primary-950 py-16 lg:py-28">
      <Image
        src="/images/accueil/siege-odyssee.webp"
        alt=""
        fill
        sizes="100vw"
        className="object-cover object-[50%_27%] opacity-35"
      />
      <div className="absolute inset-0 bg-gradient-to-r from-primary-950/80 to-primary-950/10" />
      <div className="container relative mx-auto grid items-center gap-12 px-4 lg:grid-cols-2 lg:gap-20">
        <div className="text-white">
          <h2 className="text-5xl font-bold leading-none tracking-tight lg:text-7xl">
            La FEG <span className="block text-bronze-light">en chiffres</span>
          </h2>
          <p className="mt-7 max-w-lg text-lg leading-relaxed">
            À travers des interventions régulières auprès du gouvernement et des partenaires internationaux, nous œuvrons au
            quotidien pour le développement du secteur privé gabonais.
          </p>
          <ul className="mt-8 flex flex-wrap gap-3 font-bold">
            <li className="rounded-lg border border-white/40 bg-primary-950/50 px-5 py-3">80 % du PIB national</li>
            <li className="rounded-lg border border-white/40 bg-primary-950/50 px-5 py-3">Leader du patronat</li>
          </ul>
        </div>
        <dl className="grid grid-cols-2 gap-4">
          {cartes.map((c) => (
            <div
              key={c.label}
              className={`relative flex flex-col-reverse justify-end overflow-hidden rounded-2xl bg-white ${
                c.large ? "col-span-2 p-8 lg:px-10 lg:py-12" : c.wide ? "col-span-2 p-6 lg:p-8" : "p-6 lg:p-8"
              }`}
            >
              {c.image && (
                <Image src={c.image} alt="" fill sizes="600px" className={`object-cover opacity-[0.16] grayscale ${c.position}`} />
              )}
              <dt className="relative mt-2 text-lg text-gray-800">{c.label}</dt>
              <dd
                className={`relative font-bold leading-none tracking-tight text-primary-950 ${
                  c.large ? "text-7xl lg:text-8xl" : "text-5xl lg:text-6xl"
                }`}
              >
                <Compteur value={c.value} prefix={c.prefix} />
              </dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  );
}
