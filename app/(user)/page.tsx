import Ouverture from "@/components/accueil/ouverture"
import ServicesAccueil from "@/components/accueil/services"
import PresidentAccueil from "@/components/accueil/president"
import HistoireAccueil from "@/components/accueil/histoire"
import ActualitesAccueil from "@/components/accueil/actualites"
import DocumentsAccueil from "@/components/accueil/documents"
import PartenairesAccueil from "@/components/accueil/partenaires"
import AdhesionAccueil from "@/components/accueil/adhesion"

export default function Home() {
  return (
    <>
      <Ouverture />
      <ServicesAccueil />
      <PresidentAccueil />
      <HistoireAccueil />
      <ActualitesAccueil />
      <DocumentsAccueil />
      <PartenairesAccueil />
      <AdhesionAccueil />
    </>
  )
}
