"use client";

import { useCallback, useEffect, useState } from "react";
import { DetalheTarefa } from "@/components/DetalheTarefa";
import { FiltrosQuadro, EstadoFiltros, FILTROS_VAZIOS, filtrosParaApi } from "@/components/FiltrosQuadro";
import { FormularioTarefa } from "@/components/FormularioTarefa";
import { Quadro } from "@/components/Quadro";
import { Alerta, Botao, Carregando } from "@/components/ui";
import { useProjeto } from "@/contexts/ProjetoContext";
import { useToast } from "@/contexts/ToastContext";
import { mensagemDeErro } from "@/lib/http";
import { sprintService } from "@/services/sprintService";
import { tarefaService } from "@/services/tarefaService";
import type { ColunaQuadro, Sprint, Tarefa } from "@/types";

export default function PaginaQuadro() {
  const { projeto, membros, areas, etiquetas, podeEditar } = useProjeto();
  const { avisar } = useToast();
  const chaveFiltros = `gameboard:filtros:${projeto.id}`;

  const [filtros, setFiltros] = useState<EstadoFiltros>(FILTROS_VAZIOS);
  const [filtrosLidos, setFiltrosLidos] = useState(false);
  const [colunas, setColunas] = useState<ColunaQuadro[]>([]);
  const [sprints, setSprints] = useState<Sprint[]>([]);
  const [todas, setTodas] = useState<Tarefa[]>([]);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState("");

  const [detalheId, setDetalheId] = useState<number | null>(null);
  const [formAberto, setFormAberto] = useState(false);
  const [editando, setEditando] = useState<Tarefa | null>(null);
  const [colunaInicial, setColunaInicial] = useState<number | null>(null);
  const [versao, setVersao] = useState(0);

  // Reabre o quadro com os filtros que o usuário deixou (localStorage).
  useEffect(() => {
    try {
      const salvo = localStorage.getItem(chaveFiltros);
      if (salvo) setFiltros({ ...FILTROS_VAZIOS, ...JSON.parse(salvo) });
    } catch { /* ignora */ }
    setFiltrosLidos(true);
  }, [chaveFiltros]);

  useEffect(() => {
    if (!filtrosLidos) return;
    try { localStorage.setItem(chaveFiltros, JSON.stringify(filtros)); } catch { /* ignora */ }
  }, [filtros, filtrosLidos, chaveFiltros]);

  const carregarQuadro = useCallback(async () => {
    try {
      const [q, t] = await Promise.all([
        tarefaService.quadro(projeto.id, filtrosParaApi(filtros)),
        tarefaService.listar(projeto.id), // sem filtros: usada em dependências, subtarefas e tarefa pai
      ]);
      setColunas(q);
      setTodas(t);
      setErro("");
    } catch (e) {
      setErro(mensagemDeErro(e));
    } finally {
      setCarregando(false);
    }
  }, [projeto.id, filtros]);

  useEffect(() => {
    if (filtrosLidos) carregarQuadro();
  }, [carregarQuadro, filtrosLidos]);

  useEffect(() => {
    sprintService.listar(projeto.id).then(setSprints).catch(() => setSprints([]));
  }, [projeto.id]);

  function abrirNovo(colunaId: number | null = null) {
    setEditando(null);
    setColunaInicial(colunaId);
    setFormAberto(true);
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className="text-sm text-suave">
          {podeEditar ? "Arraste os cartões entre as colunas para atualizar o estado das tarefas." : "Você tem acesso somente de leitura e comentários neste projeto."}
        </p>
        {podeEditar && <Botao onClick={() => abrirNovo()}>+ Nova tarefa</Botao>}
      </div>

      <FiltrosQuadro valor={filtros} aoMudar={setFiltros} membros={membros} areas={areas} etiquetas={etiquetas} sprints={sprints} />

      {erro && <Alerta>{erro}</Alerta>}
      {carregando ? <Carregando texto="Carregando quadro..." /> : (
        <Quadro colunas={colunas} aoMudarColunas={setColunas} areas={areas} podeEditar={podeEditar}
          aoAbrir={(t) => setDetalheId(t.id)} aoCriar={abrirNovo} aoMovida={() => tarefaService.listar(projeto.id).then(setTodas).catch(() => {})} />
      )}

      <DetalheTarefa tarefaId={detalheId} aoFechar={() => setDetalheId(null)}
        aoEditar={(t) => { setEditando(t); setFormAberto(true); }}
        aoMudar={carregarQuadro} colunas={colunas} sprints={sprints} todasTarefas={todas} versao={versao} />

      <FormularioTarefa aberto={formAberto} aoFechar={() => setFormAberto(false)} tarefa={editando}
        colunaInicialId={colunaInicial} colunas={colunas} sprints={sprints} todasTarefas={todas}
        aoSalvar={(t) => {
          setFormAberto(false);
          avisar(editando ? "Tarefa atualizada." : "Tarefa criada.", "sucesso");
          carregarQuadro();
          if (editando) { setDetalheId(t.id); setVersao((v) => v + 1); }
        }} />
    </div>
  );
}
