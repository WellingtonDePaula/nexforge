"use client";

import { useEffect, useState } from "react";
import { Icone } from "@/components/Icone";
import { Alerta, BarraProgresso, Carregando, Selo, Vazio } from "@/components/ui";
import { useProjeto } from "@/contexts/ProjetoContext";
import { PRIORIDADES } from "@/lib/constantes";
import { formatarData, porcentagem } from "@/lib/formatar";
import { mensagemDeErro } from "@/lib/http";
import { tarefaService } from "@/services/tarefaService";
import type { ItemResumo, Resumo } from "@/types";

function Destaque({ rotulo, valor, cor = "text-texto" }: { rotulo: string; valor: string | number; cor?: string }) {
  return (
    <div className="cartao p-5">
      <p className="text-xs text-suave">{rotulo}</p>
      <p className={`mt-1 font-titulo text-4xl font-semibold ${cor}`}>{valor}</p>
    </div>
  );
}

function Grupo({ titulo, itens }: { titulo: string; itens: ItemResumo[] }) {
  return (
    <section className="cartao p-5">
      <h2 className="mb-4 font-semibold">{titulo}</h2>
      {itens.length === 0 ? <p className="text-sm text-fraco">Sem dados.</p> : (
        <ul className="space-y-3">
          {itens.map((i) => (
            <li key={`${i.id}-${i.nome}`}>
              <div className="mb-1 flex justify-between text-sm">
                <span>{i.nome}</span>
                <span className="text-suave">{i.concluidas}/{i.total}</span>
              </div>
              <BarraProgresso valor={porcentagem(i.concluidas, i.total)} />
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export default function PaginaResumo() {
  const { projeto } = useProjeto();
  const [resumo, setResumo] = useState<Resumo | null>(null);
  const [erro, setErro] = useState("");

  useEffect(() => {
    tarefaService.resumo(projeto.id).then(setResumo).catch((e) => setErro(mensagemDeErro(e)));
  }, [projeto.id]);

  if (erro) return <Alerta>{erro}</Alerta>;
  if (!resumo) return <Carregando />;

  const pct = porcentagem(resumo.concluidas, resumo.total);

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-4">
        <Destaque rotulo="Tarefas" valor={resumo.total} />
        <Destaque rotulo="Concluídas" valor={resumo.concluidas} cor="text-emerald-300" />
        <Destaque rotulo="Progresso" valor={`${pct}%`} cor="text-destaque-texto" />
        <Destaque rotulo="Atrasadas" valor={resumo.atrasadas.length} cor={resumo.atrasadas.length ? "text-red-400" : "text-texto"} />
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <Grupo titulo="Por área" itens={resumo.por_area} />
        <Grupo titulo="Por responsável" itens={resumo.por_responsavel} />
        <Grupo titulo="Por coluna" itens={resumo.por_coluna} />
      </div>

      <section className="cartao p-5">
        <h2 className="mb-4 font-semibold">Tarefas atrasadas</h2>
        {resumo.atrasadas.length === 0 ? <Vazio>Nenhuma tarefa atrasada.</Vazio> : (
          <ul className="divide-y divide-borda">
            {resumo.atrasadas.map((t) => {
              const p = PRIORIDADES.find((x) => x.valor === t.prioridade);
              return (
                <li key={t.id} className="flex items-center justify-between gap-3 py-2 text-sm">
                  <span>#{t.id} {t.titulo}</span>
                  <span className="flex items-center gap-2">
                    {p && <Selo classe={p.classe}>{p.rotulo}</Selo>}
                    <span className="inline-flex items-center gap-1 text-red-400"><Icone nome="alerta" tamanho={14} />{formatarData(t.data_limite)}</span>
                  </span>
                </li>
              );
            })}
          </ul>
        )}
      </section>
    </div>
  );
}
