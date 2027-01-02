import AnnonceModal from "@/components/holiday-modal"
import Hero from "@/components/accueil/hero"
import Acces from "@/components/accueil/acces"
import Presentation from "@/components/accueil/presentation"
import Chiffres from "@/components/accueil/chiffres"
import Actualites from "@/components/accueil/actualites"
import President from "@/components/accueil/president"
import Commissions from "@/components/accueil/commissions"
import Avantages from "@/components/accueil/avantages"
import Publications from "@/components/accueil/publications"
import Rejoindre from "@/components/accueil/rejoindre"
import Partenaires from "@/components/accueil/partenaires"

export default function Home() {
  return (
    <>
      <AnnonceModal />
      <Hero />
      <Acces />
      <Presentation />
      <Chiffres />
      <Actualites />
      <President />
      <Commissions />
      <Avantages />
      <Publications />
      <Rejoindre />
      <Partenaires />
    </>
  )
}
