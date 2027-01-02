import Link from "next/link";
import { BookOpen, CalendarDays, Scale, Users } from "lucide-react";

const acces = [
  { href: "/membre", title: "Trouver une entreprise", text: "Annuaire des membres", icon: Users },
  { href: "/publications", title: "Lire nos publications", text: "Charte, guides et rapports", icon: BookOpen },
  { href: "/activite/agenda", title: "Suivre l’agenda", text: "Forums, salons et ateliers", icon: CalendarDays },
  { href: "/la-feg?tab=services", title: "Régler un différend", text: "Médiation et arbitrage", icon: Scale },
];

export default function Acces() {
  return (
    <nav aria-label="Accès rapides" className="border-b border-gray-200 bg-white">
      <ul className="container mx-auto grid grid-cols-1 divide-y divide-gray-200 px-4 sm:grid-cols-2 sm:divide-y-0 lg:grid-cols-4 lg:divide-x">
        {acces.map((a) => (
          <li key={a.href} className="lg:px-6 lg:first:pl-0 lg:last:pr-0">
            <Link href={a.href} className="group flex h-full items-center gap-4 py-5 lg:py-8">
              <a.icon aria-hidden="true" size={30} strokeWidth={1.5} className="shrink-0 text-primary-800" />
              <span>
                <span className="block font-bold text-primary-950 group-hover:underline group-hover:decoration-bronze group-hover:decoration-2 group-hover:underline-offset-4">
                  {a.title}
                </span>
                <span className="block text-gray-600">{a.text}</span>
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}
