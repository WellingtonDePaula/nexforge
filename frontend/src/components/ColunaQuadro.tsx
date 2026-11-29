"use client";

import { useDroppable } from "@dnd-kit/core";
import { Icone } from "@/components/Icone";
import { CartaoTarefa } from "@/components/CartaoTarefa";
import type { Area, ColunaQuadro as TipoColuna, Tarefa } from "@/types";

interface Props {
  coluna: TipoColuna;
  areas: Area[];
  bloqueadas: Set<number>;
  podeEditar: boolean;
  aoAbrir: (t: Tarefa) => void;
  aoCriar: (colunaId: number) => void;
}

const COR_ESTADO = {
  pendente: "bg-fraco",
  em_andamento: "bg-sky-400",
  concluida: "bg-emerald-400",
} as const;

export function ColunaQuadro({ coluna, areas, bloqueadas, podeEditar, aoAbrir, aoCriar }: Props) {
  const { setNodeRef, isOver } = useDroppable({ id: `coluna-${coluna.id}`, data: { colunaId: coluna.id } });

  // Limite WIP: conta as tarefas ativas (não arquivadas) da coluna.
  const ativas = coluna.tarefas.filter((t) => !t.arquivada).length;
  const estourou = coluna.limite_wip !== null && ativas > coluna.limite_wip;
  const noLimite = coluna.limite_wip !== null && ativas === coluna.limite_wip;

  return (
    <section
      ref={setNodeRef}
      aria-label={`Coluna ${coluna.nome}`}
      className={`flex w-72 shrink-0 flex-col rounded-lg border bg-tinta/[0.03] transition
        ${isOver ? "border-destaque bg-destaque/10" : "border-borda"}`}
    >
      <header className="flex items-center gap-2 border-b border-borda px-3 py-2.5">
        <span className={`h-2.5 w-2.5 rounded-full ${COR_ESTADO[coluna.tipo_estado]}`} />
        <h3 className="truncate text-sm font-semibold">{coluna.nome}</h3>
        <span
          title={coluna.limite_wip !== null ? `Limite WIP: ${coluna.limite_wip}` : "Sem limite WIP"}
          className={`ml-auto rounded-full px-2 py-0.5 text-xs font-medium
            ${estourou ? "bg-red-500/15 text-red-300" : noLimite ? "bg-amber-500/15 text-amber-300" : "bg-tinta/10 text-corpo"}`}
        >
          {ativas}{coluna.limite_wip !== null && ` / ${coluna.limite_wip}`}
        </span>
        {podeEditar && (
          <button onClick={() => aoCriar(coluna.id)} aria-label={`Nova tarefa em ${coluna.nome}`}
            className="rounded p-1 text-suave hover:bg-tinta/10 hover:text-texto"><Icone nome="mais" tamanho={15} /></button>
        )}
      </header>
      <div className="flex min-h-[8rem] flex-1 flex-col gap-2 overflow-y-auto p-2" style={{ maxHeight: "calc(100vh - 22rem)" }}>
        {coluna.tarefas.map((t) => (
          <CartaoTarefa key={t.id} tarefa={t} area={areas.find((a) => a.id === t.area_id)}
            bloqueada={bloqueadas.has(t.id)} podeArrastar={podeEditar && !t.arquivada} aoAbrir={() => aoAbrir(t)} />
        ))}
        {coluna.tarefas.length === 0 && <p className="py-6 text-center text-xs text-fraco">Solte uma tarefa aqui</p>}
      </div>
    </section>
  );
}
