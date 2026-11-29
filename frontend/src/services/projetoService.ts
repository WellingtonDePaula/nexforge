import { http } from "@/lib/http";
import type { Coluna, EstadoColuna, Membro, Papel, Projeto } from "@/types";

export interface DadosProjeto {
  nome?: string;
  descricao?: string | null;
  data_inicio?: string | null;
  data_termino?: string | null;
}

export interface DadosColuna {
  nome?: string;
  posicao?: number;
  tipo_estado?: EstadoColuna;
  limite_wip?: number | null;
}

export const projetoService = {
  listar: (incluirArquivados = false) =>
    http<Projeto[]>("/projetos", { query: { incluir_arquivados: incluirArquivados } }),
  obter: (id: number) => http<Projeto>(`/projetos/${id}`),
  criar: (dados: DadosProjeto & { nome: string; organizacao_id: number }) =>
    http<Projeto>("/projetos", { metodo: "POST", corpo: dados }),
  atualizar: (id: number, dados: DadosProjeto) =>
    http<Projeto>(`/projetos/${id}`, { metodo: "PATCH", corpo: dados }),
  arquivar: (id: number) => http<Projeto>(`/projetos/${id}/arquivar`, { metodo: "POST" }),
  desarquivar: (id: number) => http<Projeto>(`/projetos/${id}/desarquivar`, { metodo: "POST" }),

  listarMembros: (id: number) => http<Membro[]>(`/projetos/${id}/membros`),
  adicionarMembro: (id: number, usuarioId: number, papel: Papel) =>
    http<Membro>(`/projetos/${id}/membros`, { metodo: "POST", corpo: { usuario_id: usuarioId, papel } }),
  alterarPapel: (id: number, membroId: number, papel: Papel) =>
    http<Membro>(`/projetos/${id}/membros/${membroId}`, { metodo: "PATCH", corpo: { papel } }),
  removerMembro: (id: number, membroId: number) =>
    http(`/projetos/${id}/membros/${membroId}`, { metodo: "DELETE" }),

  listarColunas: (id: number) => http<Coluna[]>(`/projetos/${id}/colunas`),
  criarColuna: (id: number, dados: DadosColuna & { nome: string }) =>
    http<Coluna>(`/projetos/${id}/colunas`, { metodo: "POST", corpo: dados }),
  atualizarColuna: (colunaId: number, dados: DadosColuna) =>
    http<Coluna>(`/colunas/${colunaId}`, { metodo: "PATCH", corpo: dados }),
  removerColuna: (colunaId: number) => http(`/colunas/${colunaId}`, { metodo: "DELETE" }),
};
