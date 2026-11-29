import { http } from "@/lib/http";
import type {
  Anexo, ColunaQuadro, Comentario, DadosTarefa, FiltrosTarefa, RegistroHistorico, Resumo, Tarefa, TipoAnexo,
} from "@/types";

export const tarefaService = {
  quadro: (projetoId: number, filtros: FiltrosTarefa = {}) =>
    http<ColunaQuadro[]>(`/projetos/${projetoId}/quadro`, { query: { ...filtros } }),

  resumo: (projetoId: number) => http<Resumo>(`/projetos/${projetoId}/resumo`),

  listar: (projetoId: number, filtros: FiltrosTarefa = {}) =>
    http<Tarefa[]>(`/projetos/${projetoId}/tarefas`, { query: { ...filtros } }),

  obter: (id: number) => http<Tarefa>(`/tarefas/${id}`),

  criar: (projetoId: number, dados: DadosTarefa) =>
    http<Tarefa>(`/projetos/${projetoId}/tarefas`, { metodo: "POST", corpo: dados }),

  atualizar: (id: number, dados: Partial<DadosTarefa>) =>
    http<Tarefa>(`/tarefas/${id}`, { metodo: "PATCH", corpo: dados }),

  mover: (id: number, colunaId: number, justificativa?: string) =>
    http<Tarefa>(`/tarefas/${id}/mover`, {
      metodo: "POST",
      corpo: { coluna_id: colunaId, justificativa: justificativa || null },
    }),

  arquivar: (id: number) => http<Tarefa>(`/tarefas/${id}/arquivar`, { metodo: "POST" }),

  adicionarDependencia: (id: number, bloqueadoraId: number) =>
    http<Tarefa>(`/tarefas/${id}/dependencias`, { metodo: "POST", corpo: { bloqueadora_id: bloqueadoraId } }),
  removerDependencia: (id: number, bloqueadoraId: number) =>
    http(`/tarefas/${id}/dependencias/${bloqueadoraId}`, { metodo: "DELETE" }),

  listarComentarios: (id: number) => http<Comentario[]>(`/tarefas/${id}/comentarios`),
  comentar: (id: number, texto: string) =>
    http<Comentario>(`/tarefas/${id}/comentarios`, { metodo: "POST", corpo: { texto } }),
  editarComentario: (id: number, texto: string) =>
    http<Comentario>(`/comentarios/${id}`, { metodo: "PATCH", corpo: { texto } }),
  removerComentario: (id: number) => http(`/comentarios/${id}`, { metodo: "DELETE" }),

  listarAnexos: (id: number) => http<Anexo[]>(`/tarefas/${id}/anexos`),
  anexar: (id: number, dados: { tipo: TipoAnexo; referencia: string; descricao?: string | null }) =>
    http<Anexo>(`/tarefas/${id}/anexos`, { metodo: "POST", corpo: dados }),
  removerAnexo: (id: number) => http(`/anexos/${id}`, { metodo: "DELETE" }),

  historico: (id: number) => http<RegistroHistorico[]>(`/tarefas/${id}/historico`),
};
