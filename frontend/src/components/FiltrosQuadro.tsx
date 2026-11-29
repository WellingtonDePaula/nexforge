"use client";

import { useEffect, useState } from "react";
import { PRIORIDADES, TIPOS_TAREFA } from "@/lib/constantes";
import { Selecao } from "@/components/ui";
import type { Area, Etiqueta, FiltrosTarefa, Membro, Prioridade, Sprint, TipoTarefa } from "@/types";

// Estado dos filtros na tela (tudo texto, para casar com <select>/<input>).
export interface EstadoFiltros {
  busca: string;
  responsavel: string;
  area: string;
  etiqueta: string;
  sprint: string; // "" | "sem" | id
  prioridade: string;
  tipo: string;
  atrasadas: boolean;
  arquivadas: boolean;
}

export const FILTROS_VAZIOS: EstadoFiltros = {
  busca: "", responsavel: "", area: "", etiqueta: "", sprint: "", prioridade: "", tipo: "", atrasadas: false, arquivadas: false,
};

export function filtrosParaApi(f: EstadoFiltros): FiltrosTarefa {
  return {
    busca: f.busca.trim() || undefined,
    responsavel_id: f.responsavel ? Number(f.responsavel) : undefined,
    area_id: f.area ? Number(f.area) : undefined,
    etiqueta_id: f.etiqueta ? Number(f.etiqueta) : undefined,
    sprint_id: f.sprint && f.sprint !== "sem" ? Number(f.sprint) : undefined,
    sem_sprint: f.sprint === "sem" || undefined,
    prioridade: (f.prioridade || undefined) as Prioridade | undefined,
    tipo: (f.tipo || undefined) as TipoTarefa | undefined,
    atrasadas: f.atrasadas || undefined,
    arquivada: f.arquivadas || undefined,
  };
}

export function temFiltroAtivo(f: EstadoFiltros): boolean {
  return JSON.stringify(f) !== JSON.stringify(FILTROS_VAZIOS);
}

interface Props {
  valor: EstadoFiltros;
  aoMudar: (f: EstadoFiltros) => void;
  membros: Membro[];
  areas: Area[];
  etiquetas: Etiqueta[];
  sprints: Sprint[];
}

export function FiltrosQuadro({ valor, aoMudar, membros, areas, etiquetas, sprints }: Props) {
  // A busca é "debounced" para não consultar a API a cada tecla.
  const [busca, setBusca] = useState(valor.busca);
  useEffect(() => setBusca(valor.busca), [valor.busca]);
  useEffect(() => {
    if (busca === valor.busca) return;
    const t = setTimeout(() => aoMudar({ ...valor, busca }), 350);
    return () => clearTimeout(t);
  }, [busca]); // eslint-disable-line react-hooks/exhaustive-deps

  const mudar = (campo: keyof EstadoFiltros) => (e: React.ChangeEvent<HTMLSelectElement>) =>
    aoMudar({ ...valor, [campo]: e.target.value });

  return (
    <div className="cartao p-3">
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-7">
        <label className="block xl:col-span-2">
          <span className="rotulo">Buscar</span>
          <input className="campo" placeholder="Título da tarefa..." value={busca} onChange={(e) => setBusca(e.target.value)} />
        </label>
        <Selecao rotulo="Responsável" value={valor.responsavel} onChange={mudar("responsavel")}>
          <option value="">Todos</option>
          {membros.map((m) => <option key={m.usuario.id} value={m.usuario.id}>{m.usuario.nome}</option>)}
        </Selecao>
        <Selecao rotulo="Área" value={valor.area} onChange={mudar("area")}>
          <option value="">Todas</option>
          {areas.map((a) => <option key={a.id} value={a.id}>{a.nome}</option>)}
        </Selecao>
        <Selecao rotulo="Etiqueta" value={valor.etiqueta} onChange={mudar("etiqueta")}>
          <option value="">Todas</option>
          {etiquetas.map((e) => <option key={e.id} value={e.id}>{e.nome}</option>)}
        </Selecao>
        <Selecao rotulo="Sprint" value={valor.sprint} onChange={mudar("sprint")}>
          <option value="">Todas</option>
          <option value="sem">Sem sprint (backlog)</option>
          {sprints.map((s) => <option key={s.id} value={s.id}>{s.nome}</option>)}
        </Selecao>
        <Selecao rotulo="Prioridade" value={valor.prioridade} onChange={mudar("prioridade")}>
          <option value="">Todas</option>
          {PRIORIDADES.map((p) => <option key={p.valor} value={p.valor}>{p.rotulo}</option>)}
        </Selecao>
      </div>
      <div className="mt-3 flex flex-wrap items-end gap-4">
        <div className="w-48">
          <Selecao rotulo="Tipo" value={valor.tipo} onChange={mudar("tipo")}>
            <option value="">Todos</option>
            {TIPOS_TAREFA.map((t) => <option key={t.valor} value={t.valor}>{t.rotulo}</option>)}
          </Selecao>
        </div>
        <label className="flex items-center gap-2 pb-2 text-sm text-corpo">
          <input type="checkbox" className="accent-destaque" checked={valor.atrasadas} onChange={(e) => aoMudar({ ...valor, atrasadas: e.target.checked })} />
          Somente atrasadas
        </label>
        <label className="flex items-center gap-2 pb-2 text-sm text-corpo">
          <input type="checkbox" className="accent-destaque" checked={valor.arquivadas} onChange={(e) => aoMudar({ ...valor, arquivadas: e.target.checked })} />
          Arquivadas
        </label>
        {temFiltroAtivo(valor) && (
          <button onClick={() => aoMudar(FILTROS_VAZIOS)} className="pb-2 text-sm text-destaque-texto hover:underline">Limpar filtros</button>
        )}
      </div>
    </div>
  );
}
