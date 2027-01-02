import Image from "next/image";
import Link from "next/link";
import Decale from "./decale";

const etapes = [
  { title: "Remplissez le formulaire", text: "Présentez votre entreprise et la personne à contacter, directement en ligne." },
  { title: "Nous étudions votre dossier", text: "Notre équipe revient vers vous dans les plus brefs délais." },
  { title: "Réglez votre cotisation", text: "Son montant annuel dépend de la taille et du chiffre d’affaires de votre entreprise." },
];

export default function Rejoindre() {
  return (
    <section className="overflow-x-clip bg-white py-16 lg:pb-32 lg:pt-24">
      <div className="container mx-auto px-4">
        <div className="relative grid text-white lg:grid-cols-12">
          <div className="rounded-2xl bg-primary-950 p-8 pb-24 sm:p-12 sm:pb-28 lg:col-span-8 lg:py-14 lg:pl-14 lg:pr-40">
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
          <Decale
            x={60}
            y={90}
            className="relative mx-4 -mt-14 aspect-[4/3] overflow-hidden rounded-2xl shadow-[0_32px_64px_-24px_rgba(0,0,0,0.5)] sm:mx-10 lg:absolute lg:-bottom-12 lg:right-0 lg:top-12 lg:mx-0 lg:mt-0 lg:aspect-auto lg:w-[43%]"
          >
            <Image
              src="/images/marbre.jpg"
              alt="Une carte du Gabon encadrée, posée dans un salon"
              fill
              sizes="(min-width: 1024px) 50vw, 100vw"
              className="object-cover object-[50%_60%]"
            />
          </Decale>
        </div>
      </div>
    </section>
  );
}
