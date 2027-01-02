import Image from "next/image";
import Link from "next/link";

export default function Rejoindre() {
  return (
    <section className="bg-white py-16 lg:py-24">
      <div className="container mx-auto px-4">
        <div className="grid overflow-hidden rounded-2xl bg-primary-950 text-white lg:grid-cols-2">
          <div className="flex flex-col items-start justify-center p-8 sm:p-12 lg:p-16">
            <h2 className="titre !text-white">Devenez membre de la FEG</h2>
            <p className="mt-5 max-w-lg text-lg leading-relaxed text-white/90">
              L’adhésion est ouverte aux entreprises de toute taille et de toute forme juridique. La cotisation annuelle dépend de
              la taille et du chiffre d’affaires de votre entreprise.
            </p>
            <div className="mt-8 flex flex-wrap gap-4">
              <Link href="/devenir-membre" className="bouton bouton-kaki">
                Devenir membre
              </Link>
              <Link href="/contact" className="bouton border border-white/50 text-white hover:bg-white hover:text-primary-950">
                Nous contacter
              </Link>
            </div>
          </div>
          <div className="relative min-h-[280px] lg:min-h-[460px]">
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
