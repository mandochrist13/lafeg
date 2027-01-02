import Image from "next/image";

const chiffres = [
  { value: "+1 100", label: "entreprises membres" },
  { value: "80 %", label: "du PIB national" },
  { value: "18", label: "secteurs d’activité" },
  { value: "1959", label: "année de création" },
];

export default function Chiffres() {
  return (
    <section className="relative overflow-hidden bg-primary-950 py-16 text-white lg:py-24">
      <Image
        src="/images/accueil/siege-odyssee.webp"
        alt=""
        fill
        sizes="100vw"
        className="object-cover object-[50%_8%] opacity-20"
      />
      <div className="container relative mx-auto px-4">
        <h2 className="titre !text-white">La FEG en chiffres</h2>
        <dl className="mt-10 grid grid-cols-2 gap-x-6 gap-y-10 lg:mt-14 lg:grid-cols-4">
          {chiffres.map((c) => (
            <div key={c.label} className="flex flex-col-reverse justify-end">
              <dt className="mt-2 text-lg text-white/90">{c.label}</dt>
              <dd className="text-5xl font-bold tracking-tight lg:text-6xl">{c.value}</dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  );
}
