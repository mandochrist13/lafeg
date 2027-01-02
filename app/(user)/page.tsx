import Hero from "@/components/accueil/hero"
import Acces from "@/components/accueil/acces"
import Actualites from "@/components/accueil/actualites"
import Avantages from "@/components/accueil/avantages"
import President from "@/components/accueil/president"
import Chiffres from "@/components/accueil/chiffres"
import Missions from "@/components/accueil/missions"
import Publications from "@/components/accueil/publications"
import Rejoindre from "@/components/accueil/rejoindre"
import Partenaires from "@/components/accueil/partenaires"

export default function Home() {
  return (
    <>
      <Hero />
      <Acces />
      <Actualites />
      <Avantages />
      <President />
      <Chiffres />
      <Missions />
      <Publications />
      <Rejoindre />
      <Partenaires />
    </>
  )
}
