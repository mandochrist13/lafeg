const chiffres = [
  { value: "1959", label: "année de création" },
  { value: "+1 100", label: "entreprises membres" },
  { value: "80 %", label: "du PIB national" },
  { value: "18", label: "secteurs d’activité" },
];

export default function Chiffres() {
  return (
    <section className="bg-primary-950 py-12 text-white lg:py-16">
      <h2 className="sr-only">La FEG en chiffres</h2>
      <dl className="container mx-auto grid grid-cols-2 gap-x-6 gap-y-10 px-4 lg:grid-cols-4">
        {chiffres.map((c) => (
          <div key={c.label} className="flex flex-col-reverse justify-end">
            <dt className="mt-2 text-lg text-white/90">{c.label}</dt>
            <dd className="text-4xl font-bold tracking-tight lg:text-5xl">{c.value}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
