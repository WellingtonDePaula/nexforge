import { http } from "@/lib/http";
import type { Area, Etiqueta } from "@/types";

export const classificacaoService = {
  listarAreas: (organizacaoId: number) => http<Area[]>("/areas", { query: { organizacao_id: organizacaoId } }),
  criarArea: (dados: { organizacao_id: number; nome: string; cor?: string }) =>
    http<Area>("/areas", { metodo: "POST", corpo: dados }),
  atualizarArea: (id: number, dados: { nome?: string; cor?: string; ativa?: boolean }) =>
    http<Area>(`/areas/${id}`, { metodo: "PATCH", corpo: dados }),
  excluirArea: (id: number) => http(`/areas/${id}`, { metodo: "DELETE" }),

  listarEtiquetas: (organizacaoId: number) =>
    http<Etiqueta[]>("/etiquetas", { query: { organizacao_id: organizacaoId } }),
  criarEtiqueta: (dados: { organizacao_id: number; nome: string; cor?: string }) =>
    http<Etiqueta>("/etiquetas", { metodo: "POST", corpo: dados }),
  atualizarEtiqueta: (id: number, dados: { nome?: string; cor?: string }) =>
    http<Etiqueta>(`/etiquetas/${id}`, { metodo: "PATCH", corpo: dados }),
  excluirEtiqueta: (id: number) => http(`/etiquetas/${id}`, { metodo: "DELETE" }),
};
