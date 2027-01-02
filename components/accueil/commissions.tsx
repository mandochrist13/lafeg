import Image from "next/image";
import Link from "next/link";
import { commissions } from "@/lib/commissions";

const initiales = (name: string) =>
  name
    .split(/[\s-]+/)
    .map((w) => w[0])
    .filter((_, i, all) => i === 0 || i === all.length - 1)
    .join("");

export default function Commissions() {
  return (
    <section className="bg-olive-50 py-16 lg:py-24">
      <div className="container mx-auto grid gap-10 px-4 lg:grid-cols-12 lg:gap-16">
        <div className="lg:col-span-4">
          <h2 className="titre">Neuf commissions à votre service</h2>
          <p className="mt-5 text-lg leading-relaxed text-gray-700">
            Dirigées par des experts, elles accompagnent nos membres sur les grands sujets de la vie des entreprises. En adhérant,
            vous pouvez y participer.
          </p>
          <Link href="/la-feg?tab=gouvernance" className="bouton bouton-vert mt-8">
            Voir la gouvernance
          </Link>
        </div>
        <ul className="grid gap-x-10 sm:grid-cols-2 lg:col-span-8">
          {commissions.map((c) => (
            <li key={c.id} className="flex items-center gap-5 border-t border-gray-300/70 py-4">
              {c.image ? (
                <Image
                  src={c.image}
                  alt=""
                  width={144}
                  height={144}
                  className="h-[4.5rem] w-[4.5rem] shrink-0 rounded-full object-cover object-top"
                />
              ) : (
                <span
                  aria-hidden="true"
                  className="flex h-[4.5rem] w-[4.5rem] shrink-0 items-center justify-center rounded-full bg-olive-100 text-lg font-bold text-primary-900"
                >
                  {initiales(c.name)}
                </span>
              )}
              <div>
                <h3 className="font-bold leading-snug text-primary-950">{c.role}</h3>
                <p className="mt-0.5 text-gray-600">{c.name}</p>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
