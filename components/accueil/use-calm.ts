import { useEffect, useState } from "react";

/**
 * Vrai si le visiteur a demandé moins d'animations dans son système.
 * Lu après le montage pour que le premier rendu soit identique à celui du serveur.
 */
export function useCalm() {
  const [calm, setCalm] = useState(false);
  useEffect(() => {
    const query = window.matchMedia("(prefers-reduced-motion: reduce)");
    const sync = () => setCalm(query.matches);
    sync();
    query.addEventListener("change", sync);
    return () => query.removeEventListener("change", sync);
  }, []);
  return calm;
}
