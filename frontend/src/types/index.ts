// Tipos das entidades do minimundo, espelhando os schemas da API.

export type Papel = "observador" | "membro" | "gerente";
export type TipoTarefa = "funcionalidade" | "bug" | "asset" | "melhoria" | "documentacao";
export type Prioridade = "baixa" | "media" | "alta" | "critica";
export type EstadoColuna = "pendente" | "em_andamento" | "concluida";
export type StatusSprint = "planejada" | "ativa" | "encerrada";
export type TipoAnexo = "link" | "imagem_referencia" | "commit" | "build" | "asset_unity";

export interface Organizacao {
  id: number;
  nome: string;
}

export interface OrganizacaoAdmin extends Organizacao {
  codigo_convite: string;
  criado_em: string;
}

export interface UsuarioResumo {
  id: number;
  nome: string;
}

export interface Usuario extends UsuarioResumo {
  email: string;
  criado_em: string;
  observacao: string | null;
  superadmin: boolean;
  ativo: boolean;
  organizacoes: Organizacao[];
}

export interface Projeto {
  id: number;
  nome: string;
  descricao: string | null;
  organizacao_id: number;
  criado_em: string;
  data_inicio: string | null;
  data_termino: string | null;
  arquivado: boolean;
}

export interface Membro {
  id: number;
  projeto_id: number;
  papel: Papel;
  data_entrada: string;
  usuario: UsuarioResumo;
}

export interface Coluna {
  id: number;
  projeto_id: number;
  nome: string;
  posicao: number;
  tipo_estado: EstadoColuna;
  limite_wip: number | null;
}

export interface Sprint {
  id: number;
  projeto_id: number;
  nome: string;
  objetivo: string | null;
  data_inicio: string;
  data_fim: string;
  status: StatusSprint;
  total_tarefas: number;
  tarefas_concluidas: number;
}

export interface Area {
  id: number;
  nome: string;
  cor: string;
  ativa: boolean;
  organizacao_id: number;
}

export interface Etiqueta {
  id: number;
  nome: string;
  cor: string;
  organizacao_id: number;
}

export interface Tarefa {
  id: number;
  projeto_id: number;
  titulo: string;
  descricao: string | null;
  tipo: TipoTarefa;
  prioridade: Prioridade;
  coluna_id: number;
  area_id: number;
  sprint_id: number | null;
  criador_id: number;
  estimativa_horas: number | null;
  data_criacao: string;
  data_limite: string | null;
  data_conclusao: string | null;
  referencia_unity: string | null;
  arquivada: boolean;
  tarefa_pai_id: number | null;
  concluida: boolean;
  responsaveis: UsuarioResumo[];
  etiquetas: Etiqueta[];
  bloqueadoras_ids: number[];
}

export interface ColunaQuadro extends Coluna {
  tarefas: Tarefa[];
}

export interface Comentario {
  id: number;
  tarefa_id: number;
  texto: string;
  criado_em: string;
  editado: boolean;
  autor: UsuarioResumo;
}

export interface Anexo {
  id: number;
  tarefa_id: number;
  tipo: TipoAnexo;
  referencia: string;
  descricao: string | null;
  criado_em: string;
  autor: UsuarioResumo;
}

export interface RegistroHistorico {
  id: number;
  tarefa_id: number;
  campo: string;
  valor_anterior: string | null;
  valor_novo: string | null;
  criado_em: string;
  justificativa: string | null;
  usuario: UsuarioResumo;
}

export interface ItemResumo {
  id: number;
  nome: string;
  total: number;
  concluidas: number;
}

export interface Resumo {
  total: number;
  concluidas: number;
  por_area: ItemResumo[];
  por_responsavel: ItemResumo[];
  por_coluna: ItemResumo[];
  atrasadas: { id: number; titulo: string; data_limite: string; prioridade: Prioridade }[];
}

export interface FiltrosTarefa {
  responsavel_id?: number;
  area_id?: number;
  etiqueta_id?: number;
  sprint_id?: number;
  sem_sprint?: boolean;
  prioridade?: Prioridade;
  tipo?: TipoTarefa;
  busca?: string;
  atrasadas?: boolean;
  arquivada?: boolean;
}

export interface DadosTarefa {
  titulo: string;
  descricao?: string | null;
  tipo?: TipoTarefa;
  prioridade?: Prioridade;
  coluna_id?: number | null;
  area_id: number;
  sprint_id?: number | null;
  estimativa_horas?: number | null;
  data_limite?: string | null;
  referencia_unity?: string | null;
  tarefa_pai_id?: number | null;
  responsaveis_ids?: number[];
  etiquetas_ids?: number[];
}
