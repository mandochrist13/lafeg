import Image from "next/image";
import Link from "next/link";

const etapes = [
  { title: "Remplissez le formulaire", text: "Présentez votre entreprise et la personne à contacter, directement en ligne." },
  { title: "Nous étudions votre dossier", text: "Notre équipe revient vers vous dans les plus brefs délais." },
  { title: "Réglez votre cotisation", text: "Son montant annuel dépend de la taille et du chiffre d’affaires de votre entreprise." },
];

export default function Rejoindre() {
  return (
    <section className="bg-white py-16 lg:py-24">
      <div className="container mx-auto px-4">
        <div className="grid overflow-hidden rounded-2xl bg-primary-950 text-white lg:grid-cols-2">
          <div className="p-8 sm:p-12 lg:p-14">
            <h2 className="titre !text-white">Devenez membre en trois étapes</h2>
            <ol className="mt-8 space-y-6">
              {etapes.map((e, i) => (
                <li key={e.title} className="flex gap-5">
                  <span
                    aria-hidden="true"
                    className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-bronze font-bold text-bronze-light"
                  >
                    {i + 1}
                  </span>
                  <div>
                    <h3 className="text-xl font-bold">{e.title}</h3>
                    <p className="mt-1 leading-relaxed text-white/85">{e.text}</p>
                  </div>
                </li>
              ))}
            </ol>
            <div className="mt-10 flex flex-wrap gap-4">
              <Link href="/devenir-membre" className="bouton bouton-kaki">
                Devenir membre
              </Link>
              <Link href="/contact" className="bouton border border-white/50 text-white hover:bg-white hover:text-primary-950">
                Nous contacter
              </Link>
            </div>
          </div>
          <div className="relative min-h-[280px]">
            <Image
              src="/images/marbre.jpg"
              alt="Une carte du Gabon encadrée, posée dans un salon"
              fill
              sizes="(min-width: 1024px) 50vw, 100vw"
              className="object-cover object-[50%_60%]"
            />
          </div>
        </div>
      </div>
    </section>
  );
}
