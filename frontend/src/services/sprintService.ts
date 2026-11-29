import { http } from "@/lib/http";
import type { Sprint } from "@/types";

export interface DadosSprint {
  nome?: string;
  objetivo?: string | null;
  data_inicio?: string;
  data_fim?: string;
}

export const sprintService = {
  listar: (projetoId: number) => http<Sprint[]>(`/projetos/${projetoId}/sprints`),
  criar: (projetoId: number, dados: DadosSprint & { nome: string; data_inicio: string; data_fim: string }) =>
    http<Sprint>(`/projetos/${projetoId}/sprints`, { metodo: "POST", corpo: dados }),
  atualizar: (id: number, dados: DadosSprint) => http<Sprint>(`/sprints/${id}`, { metodo: "PATCH", corpo: dados }),
  ativar: (id: number) => http<Sprint>(`/sprints/${id}/ativar`, { metodo: "POST" }),
  encerrar: (id: number, destino: "proxima" | "backlog") =>
    http<Sprint>(`/sprints/${id}/encerrar`, { metodo: "POST", corpo: { destino } }),
};
