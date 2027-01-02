import Image from "next/image";
import Link from "next/link";

export default function President() {
  return (
    <section className="bg-white py-16 lg:py-24">
      <div className="container mx-auto grid items-center gap-10 px-4 lg:grid-cols-2 lg:gap-16">
        <Image
          src="/images/accueil/president-bureau.webp"
          alt="Alain-Claude Kouakoua dans son bureau de la FEG"
          width={1188}
          height={792}
          sizes="(min-width: 1024px) 50vw, 100vw"
          className="aspect-[4/3] w-full rounded-xl object-cover object-[45%_50%] lg:aspect-[5/5]"
        />
        <div>
          <h2 className="titre">Le mot du président</h2>
          <blockquote className="mt-8 border-l-4 border-bronze pl-6 text-xl leading-relaxed text-primary-950 lg:text-2xl lg:leading-relaxed">
            « L’histoire économique d’un pays ne s’écrit pas dans les administrations. Elle s’écrit sur le terrain, dans la sueur
            des ateliers et le risque des entrepreneurs. »
          </blockquote>
          <p className="mt-8 font-bold text-primary-950">Alain-Claude Kouakoua</p>
          <p className="text-gray-600">Président de la FEG</p>
          <p className="mt-6 max-w-xl leading-relaxed text-gray-700">
            Né en 1960 et originaire de Lambaréné, il dirige le groupe ACK, présent dans le BTP, les assurances et les services. À
            la tête du patronat gabonais, il veut placer l’entreprise « au cœur de notre souveraineté économique ».
          </p>
          <Link href="/la-feg?tab=presidence" className="bouton bouton-vert mt-8">
            Lire sa biographie
          </Link>
        </div>
      </div>
    </section>
  );
}
