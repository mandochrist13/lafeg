"use client";

import Image from "next/image";
import { useEffect, useRef } from "react";
import { X } from "lucide-react";

const KEY = "feg-annonce-nomination";

/** Annonce affichée une seule fois par visite. */
export default function HolidayModal() {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    try {
      if (sessionStorage.getItem(KEY)) return;
    } catch {
      // Stockage indisponible : on affiche simplement l'annonce.
    }
    const timer = setTimeout(() => {
      ref.current?.showModal();
      try {
        sessionStorage.setItem(KEY, "1");
      } catch {}
    }, 1500);
    return () => clearTimeout(timer);
  }, []);

  const close = () => ref.current?.close();

  return (
    <dialog
      ref={ref}
      aria-label="Nomination de Gina Eyama Ondo au poste de Secrétaire Général"
      onClick={(e) => e.target === e.currentTarget && close()}
      className="m-auto w-[min(92vw,80svh,560px)] overflow-visible rounded-xl bg-transparent p-0 backdrop:bg-black/60"
    >
      <Image
        src="/images/nomitation.jpg"
        alt="Le Président de la FEG annonce la nomination de Madame Gina Eyama Ondo au poste de Secrétaire Général."
        width={1080}
        height={1080}
        className="h-auto w-full rounded-xl"
      />
      <button
        type="button"
        onClick={close}
        aria-label="Fermer"
        className="absolute right-3 top-3 rounded-full bg-white p-2 text-primary-950 shadow-md hover:bg-olive-50"
      >
        <X size={22} />
      </button>
    </dialog>
  );
}
