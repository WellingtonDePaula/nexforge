"use client";

import {
  DndContext, DragEndEvent, DragOverlay, DragStartEvent, KeyboardSensor, MouseSensor, TouchSensor, useSensor, useSensors,
} from "@dnd-kit/core";
import { FormEvent, useState } from "react";
import { CartaoVisual } from "@/components/CartaoTarefa";
import { ColunaQuadro } from "@/components/ColunaQuadro";
import { AreaTexto, Alerta, Botao, Modal } from "@/components/ui";
import { useToast } from "@/contexts/ToastContext";
import { ErroApi, mensagemDeErro } from "@/lib/http";
import { tarefaService } from "@/services/tarefaService";
import type { Area, ColunaQuadro as TipoColuna, Tarefa } from "@/types";

interface Props {
  colunas: TipoColuna[];
  aoMudarColunas: (c: TipoColuna[]) => void;
  areas: Area[];
  podeEditar: boolean;
  aoAbrir: (t: Tarefa) => void;
  aoCriar: (colunaId: number) => void;
  /** Chamado após mover com sucesso (para atualizar resumos/listas). */
  aoMovida: () => void;
}

interface Pendente { tarefa: Tarefa; colunaId: number }

function moverLocalmente(colunas: TipoColuna[], tarefaId: number, destinoId: number, atualizada?: Tarefa): TipoColuna[] {
  let tarefa: Tarefa | undefined;
  colunas.forEach((c) => { tarefa = tarefa ?? c.tarefas.find((t) => t.id === tarefaId); });
  if (!tarefa) return colunas;
  const nova = atualizada ?? { ...tarefa, coluna_id: destinoId };
  return colunas.map((c) => ({
    ...c,
    tarefas: c.id === destinoId
      ? [...c.tarefas.filter((t) => t.id !== tarefaId), nova].sort((a, b) => a.id - b.id)
      : c.tarefas.filter((t) => t.id !== tarefaId),
  }));
}

export function Quadro({ colunas, aoMudarColunas, areas, podeEditar, aoAbrir, aoCriar, aoMovida }: Props) {
  const { avisar } = useToast();
  const [ativa, setAtiva] = useState<Tarefa | null>(null);
  const [pendente, setPendente] = useState<Pendente | null>(null);
  const [justificativa, setJustificativa] = useState("");
  const [erroJust, setErroJust] = useState("");
  const [enviando, setEnviando] = useState(false);

  // Mouse com distância mínima (permite clicar para abrir), toque com atraso (permite rolar) e teclado (acessibilidade).
  const sensores = useSensors(
    useSensor(MouseSensor, { activationConstraint: { distance: 6 } }),
    useSensor(TouchSensor, { activationConstraint: { delay: 200, tolerance: 8 } }),
    useSensor(KeyboardSensor),
  );

  const todas = colunas.flatMap((c) => c.tarefas);
  // RN036: tarefa bloqueada = tem bloqueadora que ainda não está concluída.
  const concluidas = new Set(todas.filter((t) => t.concluida).map((t) => t.id));
  const bloqueadas = new Set(todas.filter((t) => t.bloqueadoras_ids.some((id) => !concluidas.has(id))).map((t) => t.id));

  async function executarMovimento(tarefa: Tarefa, colunaId: number, motivo?: string) {
    const anteriores = colunas;
    aoMudarColunas(moverLocalmente(colunas, tarefa.id, colunaId)); // otimista
    try {
      const atualizada = await tarefaService.mover(tarefa.id, colunaId, motivo);
      aoMudarColunas(moverLocalmente(anteriores, tarefa.id, colunaId, atualizada));
      aoMovida();
      return true;
    } catch (err) {
      aoMudarColunas(anteriores); // desfaz
      // Gerente movendo tarefa bloqueada: a API pede justificativa (RN036).
      if (err instanceof ErroApi && err.status === 400 && /justificativa/i.test(err.message) && !motivo) {
        setPendente({ tarefa, colunaId });
        setJustificativa("");
        setErroJust("");
      } else {
        avisar(mensagemDeErro(err), "erro");
      }
      return false;
    }
  }

  function aoComecar(ev: DragStartEvent) {
    setAtiva((ev.active.data.current?.tarefa as Tarefa) ?? null);
  }

  async function aoSoltar(ev: DragEndEvent) {
    setAtiva(null);
    const tarefa = ev.active.data.current?.tarefa as Tarefa | undefined;
    const destino = ev.over?.data.current?.colunaId as number | undefined;
    if (!tarefa || !destino) return;
    const atual = colunas.find((c) => c.tarefas.some((t) => t.id === tarefa.id));
    if (!atual || atual.id === destino) return;
    await executarMovimento(tarefa, destino);
  }

  async function confirmarJustificativa(e: FormEvent) {
    e.preventDefault();
    if (!pendente) return;
    if (!justificativa.trim()) return setErroJust("Informe o motivo para mover uma tarefa bloqueada.");
    setEnviando(true);
    const ok = await executarMovimento(pendente.tarefa, pendente.colunaId, justificativa.trim());
    setEnviando(false);
    if (ok) setPendente(null);
  }

  return (
    <>
      <DndContext sensors={sensores} onDragStart={aoComecar} onDragEnd={aoSoltar} onDragCancel={() => setAtiva(null)}>
        <div className="flex items-start gap-4 overflow-x-auto pb-4">
          {colunas.map((c) => (
            <ColunaQuadro key={c.id} coluna={c} areas={areas} bloqueadas={bloqueadas} podeEditar={podeEditar}
              aoAbrir={aoAbrir} aoCriar={aoCriar} />
          ))}
        </div>
        <DragOverlay>
          {ativa && <CartaoVisual tarefa={ativa} area={areas.find((a) => a.id === ativa.area_id)} bloqueada={bloqueadas.has(ativa.id)} sobreposicao />}
        </DragOverlay>
      </DndContext>

      <Modal aberto={!!pendente} aoFechar={() => setPendente(null)} titulo="Mover tarefa bloqueada">
        <form onSubmit={confirmarJustificativa} className="space-y-4">
          <Alerta tipo="info">
            “{pendente?.tarefa.titulo}” depende de tarefas ainda não concluídas. Como gerente, você pode mover mesmo assim,
            mas o motivo ficará registrado no histórico (RN036).
          </Alerta>
          {erroJust && <Alerta>{erroJust}</Alerta>}
          <AreaTexto rotulo="Justificativa" value={justificativa} onChange={(e) => setJustificativa(e.target.value)} autoFocus />
          <div className="flex justify-end gap-2">
            <Botao type="button" variante="fantasma" onClick={() => setPendente(null)}>Cancelar</Botao>
            <Botao type="submit" carregando={enviando}>Mover mesmo assim</Botao>
          </div>
        </form>
      </Modal>
    </>
  );
}
