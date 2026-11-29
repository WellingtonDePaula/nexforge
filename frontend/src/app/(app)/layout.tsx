"use client";

import { useRouter } from "next/navigation";
import { ReactNode, useEffect } from "react";
import { Navbar } from "@/components/Navbar";
import { Carregando } from "@/components/ui";
import { useAuth } from "@/contexts/AuthContext";

// Layout das telas autenticadas: garante usuário carregado e mostra a barra de navegação.
export default function LayoutAutenticado({ children }: { children: ReactNode }) {
  const { usuario, carregando } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!carregando && !usuario) router.replace("/login");
  }, [carregando, usuario, router]);

  if (carregando || !usuario) return <Carregando />;
  return (
    <>
      <Navbar />
      <main className="mx-auto max-w-[1600px] px-4 py-6">{children}</main>
    </>
  );
}
