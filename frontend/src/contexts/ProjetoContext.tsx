"use client";

import { createContext, ReactNode, useCallback, useContext, useEffect, useState } from "react";
import { useAuth } from "@/contexts/AuthContext";
import { Alerta, Carregando } from "@/components/ui";
import { mensagemDeErro } from "@/lib/http";
import { classificacaoService } from "@/services/classificacaoService";
import { projetoService } from "@/services/projetoService";
import type { Area, Etiqueta, Membro, Papel, Projeto } from "@/types";

interface ContextoProjeto {
  projeto: Projeto;
  membros: Membro[];
  areas: Area[];
  etiquetas: Etiqueta[];
  /** Papel do usuário no projeto (superadmin é tratado como gerente). */
  papel: Papel;
  ehGerente: boolean;
  /** Pode criar/editar tarefas (RN018, RN040) e o projeto não está arquivado (RN013). */
  podeEditar: boolean;
  recarregar: () => Promise<void>;
}

const Contexto = createContext<ContextoProjeto | null>(null);

export function ProjetoProvider({ projetoId, children }: { projetoId: number; children: ReactNode }) {
  const { usuario } = useAuth();
  const [dados, setDados] = useState<Omit<ContextoProjeto, "recarregar" | "papel" | "ehGerente" | "podeEditar"> | null>(null);
  const [erro, setErro] = useState("");

  const recarregar = useCallback(async () => {
    try {
      const projeto = await projetoService.obter(projetoId);
      const [membros, areas, etiquetas] = await Promise.all([
        projetoService.listarMembros(projetoId),
        classificacaoService.listarAreas(projeto.organizacao_id),
        classificacaoService.listarEtiquetas(projeto.organizacao_id),
      ]);
      setDados({ projeto, membros, areas, etiquetas });
      setErro("");
    } catch (e) {
      setErro(mensagemDeErro(e));
    }
  }, [projetoId]);

  useEffect(() => { recarregar(); }, [recarregar]);

  if (erro) return <Alerta>{erro}</Alerta>;
  if (!dados || !usuario) return <Carregando texto="Carregando projeto..." />;

  const meuPapel = dados.membros.find((m) => m.usuario.id === usuario.id)?.papel;
  const papel: Papel = usuario.superadmin ? "gerente" : meuPapel ?? "observador";
  const ehGerente = papel === "gerente";
  const podeEditar = (ehGerente || papel === "membro") && !dados.projeto.arquivado;

  return <Contexto.Provider value={{ ...dados, papel, ehGerente, podeEditar, recarregar }}>{children}</Contexto.Provider>;
}

export function useProjeto() {
  const ctx = useContext(Contexto);
  if (!ctx) throw new Error("useProjeto fora do ProjetoProvider");
  return ctx;
}
