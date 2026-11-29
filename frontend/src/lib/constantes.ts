import type {
  EstadoColuna, Papel, Prioridade, StatusSprint, TipoAnexo, TipoTarefa,
} from "@/types";

export const TIPOS_TAREFA: { valor: TipoTarefa; rotulo: string }[] = [
  { valor: "funcionalidade", rotulo: "Funcionalidade" },
  { valor: "bug", rotulo: "Bug" },
  { valor: "asset", rotulo: "Asset" },
  { valor: "melhoria", rotulo: "Melhoria" },
  { valor: "documentacao", rotulo: "Documentação" },
];

export const PRIORIDADES: { valor: Prioridade; rotulo: string; classe: string }[] = [
  { valor: "baixa", rotulo: "Baixa", classe: "bg-tinta/10 text-corpo ring-tinta/15" },
  { valor: "media", rotulo: "Média", classe: "bg-sky-500/15 text-sky-300 ring-sky-500/30" },
  { valor: "alta", rotulo: "Alta", classe: "bg-amber-500/15 text-amber-300 ring-amber-500/30" },
  { valor: "critica", rotulo: "Crítica", classe: "bg-red-500/15 text-red-300 ring-red-500/30" },
];

export const PAPEIS: { valor: Papel; rotulo: string }[] = [
  { valor: "gerente", rotulo: "Gerente" },
  { valor: "membro", rotulo: "Membro" },
  { valor: "observador", rotulo: "Observador" },
];

export const ESTADOS_COLUNA: { valor: EstadoColuna; rotulo: string }[] = [
  { valor: "pendente", rotulo: "Pendente" },
  { valor: "em_andamento", rotulo: "Em andamento" },
  { valor: "concluida", rotulo: "Concluída" },
];

export const STATUS_SPRINT: Record<StatusSprint, { rotulo: string; classe: string }> = {
  planejada: { rotulo: "Planejada", classe: "bg-tinta/10 text-corpo ring-tinta/15" },
  ativa: { rotulo: "Ativa", classe: "bg-emerald-500/15 text-emerald-300 ring-emerald-500/30" },
  encerrada: { rotulo: "Encerrada", classe: "bg-tinta/5 text-fraco ring-tinta/10" },
};

export const TIPOS_ANEXO: { valor: TipoAnexo; rotulo: string }[] = [
  { valor: "link", rotulo: "Link" },
  { valor: "imagem_referencia", rotulo: "Imagem de referência" },
  { valor: "commit", rotulo: "Commit" },
  { valor: "build", rotulo: "Build" },
  { valor: "asset_unity", rotulo: "Asset Unity" },
];

export function rotuloDe<T extends string>(lista: { valor: T; rotulo: string }[], valor: T | string) {
  return lista.find((i) => i.valor === valor)?.rotulo ?? valor;
}
