import Image from "next/image";

export default function Loading() {
  return (
    <div role="status" className="fixed inset-0 z-[9999] flex items-center justify-center bg-white">
      <Image src="/logo (1).png" alt="" width={398} height={72} priority className="h-9 w-auto animate-pulse" />
      <span className="sr-only">Chargement de la page</span>
    </div>
  );
}
