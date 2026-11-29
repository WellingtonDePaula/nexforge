"use client";

import { useRouter } from "next/navigation";
import { createContext, ReactNode, useCallback, useContext, useEffect, useState } from "react";
import { authService } from "@/services/authService";
import type { Organizacao, Usuario } from "@/types";

interface ContextoAuth {
  usuario: Usuario | null;
  carregando: boolean;
  organizacao: Organizacao | null;
  escolherOrganizacao: (id: number) => void;
  definirUsuario: (u: Usuario | null) => void;
  sair: () => Promise<void>;
}

const Contexto = createContext<ContextoAuth | null>(null);
const CHAVE_ORG = "gameboard:organizacao";

export function AuthProvider({ children }: { children: ReactNode }) {
  const router = useRouter();
  const [usuario, setUsuario] = useState<Usuario | null>(null);
  const [carregando, setCarregando] = useState(true);
  const [orgId, setOrgId] = useState<number | null>(null);

  useEffect(() => {
    authService.eu().then(setUsuario).catch(() => setUsuario(null)).finally(() => setCarregando(false));
    try {
      const salvo = localStorage.getItem(CHAVE_ORG);
      if (salvo) setOrgId(Number(salvo));
    } catch { /* localStorage indisponível */ }
  }, []);

  // Disparado pelo cliente HTTP quando não foi possível renovar a sessão.
  useEffect(() => {
    const aoExpirar = () => { setUsuario(null); router.replace("/login"); };
    window.addEventListener("sessao-expirada", aoExpirar);
    return () => window.removeEventListener("sessao-expirada", aoExpirar);
  }, [router]);

  const escolherOrganizacao = useCallback((id: number) => {
    setOrgId(id);
    try { localStorage.setItem(CHAVE_ORG, String(id)); } catch { /* ignora */ }
  }, []);

  const sair = useCallback(async () => {
    try { await authService.logout(); } catch { /* segue mesmo assim */ }
    setUsuario(null);
    router.replace("/login");
  }, [router]);

  const organizacao =
    usuario?.organizacoes.find((o) => o.id === orgId) ?? usuario?.organizacoes[0] ?? null;

  return (
    <Contexto.Provider value={{ usuario, carregando, organizacao, escolherOrganizacao, definirUsuario: setUsuario, sair }}>
      {children}
    </Contexto.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(Contexto);
  if (!ctx) throw new Error("useAuth fora do AuthProvider");
  return ctx;
}
