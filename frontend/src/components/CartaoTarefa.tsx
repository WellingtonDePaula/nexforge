"use client";

import { useDraggable } from "@dnd-kit/core";
import { PRIORIDADES, TIPOS_TAREFA, rotuloDe } from "@/lib/constantes";
import { estaAtrasada, formatarData } from "@/lib/formatar";
import { Icone } from "@/components/Icone";
import { Selo } from "@/components/ui";
import type { Area, Tarefa } from "@/types";

interface PropsVisual {
  tarefa: Tarefa;
  area?: Area;
  bloqueada: boolean;
  aoAbrir?: () => void;
  arrastando?: boolean;
  sobreposicao?: boolean;
}

function iniciais(nome: string) {
  return nome.split(" ").filter(Boolean).slice(0, 2).map((p) => p[0]?.toUpperCase()).join("");
}

/** Aparência do cartão (usada no quadro e na sobreposição do arrasto). */
export function CartaoVisual({ tarefa, area, bloqueada, aoAbrir, arrastando, sobreposicao }: PropsVisual) {
  const prioridade = PRIORIDADES.find((p) => p.valor === tarefa.prioridade);
  const atrasada = estaAtrasada(tarefa.data_limite, tarefa.concluida);

  return (
    <div
      onClick={aoAbrir}
      className={`group rounded-md border bg-painel p-3 text-left transition
        ${arrastando ? "opacity-40" : ""} ${sobreposicao ? "border-destaque shadow-lg" : "border-borda hover:border-destaque/60"}
        ${tarefa.arquivada ? "opacity-60" : ""}`}
    >
      <div className="mb-2 flex items-center gap-1.5">
        {area && <span className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ background: area.cor }} title={area.nome} />}
        <span className="truncate text-xs text-suave">{area?.nome ?? "Sem área"}</span>
        <span className="ml-auto text-[11px] text-fraco">#{tarefa.id}</span>
      </div>

      <p className={`text-sm font-medium leading-snug ${tarefa.concluida ? "text-suave line-through" : ""}`}>{tarefa.titulo}</p>

      <div className="mt-2 flex flex-wrap gap-1.5">
        <Selo classe="bg-tinta/5 text-corpo ring-tinta/10">{rotuloDe(TIPOS_TAREFA, tarefa.tipo)}</Selo>
        {prioridade && <Selo classe={prioridade.classe}>{prioridade.rotulo}</Selo>}
        {bloqueada && <Selo classe="bg-red-500/15 text-red-300 ring-red-500/30"><Icone nome="cadeado" tamanho={11} className="mr-1" />Bloqueada</Selo>}
        {tarefa.tarefa_pai_id && <Selo><Icone nome="subtarefa" tamanho={11} className="mr-1" />Subtarefa</Selo>}
        {tarefa.arquivada && <Selo>Arquivada</Selo>}
      </div>

      {tarefa.etiquetas.length > 0 && (
        <div className="mt-2 flex flex-wrap gap-1">
          {tarefa.etiquetas.map((e) => (
            <span key={e.id} className="rounded px-1.5 py-0.5 text-[10px] font-medium text-texto" style={{ background: `${e.cor}99` }}>{e.nome}</span>
          ))}
        </div>
      )}

      <div className="mt-3 flex items-center justify-between text-xs">
        <span className={`inline-flex items-center gap-1 ${atrasada ? "font-medium text-red-400" : "text-fraco"}`}>
          {tarefa.data_limite && (<><Icone nome={atrasada ? "alerta" : "calendario"} tamanho={13} />{formatarData(tarefa.data_limite)}</>)}
        </span>
        <div className="flex -space-x-1.5">
          {tarefa.responsaveis.slice(0, 4).map((u) => (
            <span key={u.id} title={u.nome}
              className="flex h-6 w-6 items-center justify-center rounded-full border border-painel bg-destaque text-[10px] font-semibold text-destaque-sobre">
              {iniciais(u.nome)}
            </span>
          ))}
          {tarefa.responsaveis.length > 4 && (
            <span className="flex h-6 w-6 items-center justify-center rounded-full border border-painel bg-tinta/15 text-texto text-[10px]">+{tarefa.responsaveis.length - 4}</span>
          )}
        </div>
      </div>
    </div>
  );
}

/** Cartão arrastável. */
export function CartaoTarefa({ tarefa, area, bloqueada, podeArrastar, aoAbrir }: Omit<PropsVisual, "arrastando" | "sobreposicao"> & { podeArrastar: boolean }) {
  const { attributes, listeners, setNodeRef, isDragging } = useDraggable({
    id: `tarefa-${tarefa.id}`,
    data: { tarefa },
    disabled: !podeArrastar,
  });

  return (
    <div ref={setNodeRef} {...attributes} {...listeners} className={podeArrastar ? "cursor-grab active:cursor-grabbing" : ""}>
      <CartaoVisual tarefa={tarefa} area={area} bloqueada={bloqueada} aoAbrir={aoAbrir} arrastando={isDragging} />
    </div>
  );
}
