"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useCallback, useEffect, useState } from "react";
import { Icone } from "@/components/Icone";
import { Alerta, AreaTexto, Botao, BarraProgresso, Campo, Carregando, Modal, Selo, Selecao, Vazio } from "@/components/ui";
import { FILTROS_VAZIOS } from "@/components/FiltrosQuadro";
import { useProjeto } from "@/contexts/ProjetoContext";
import { useToast } from "@/contexts/ToastContext";
import { STATUS_SPRINT } from "@/lib/constantes";
import { formatarData, porcentagem } from "@/lib/formatar";
import { mensagemDeErro } from "@/lib/http";
import { sprintService } from "@/services/sprintService";
import type { Sprint } from "@/types";

const FORM_VAZIO = { nome: "", objetivo: "", data_inicio: "", data_fim: "" };

export default function PaginaSprints() {
  const router = useRouter();
  const { projeto, ehGerente } = useProjeto();
  const { avisar } = useToast();
  const gerencia = ehGerente && !projeto.arquivado; // RN018: gerentes administram sprints

  const [sprints, setSprints] = useState<Sprint[]>([]);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState("");

  const [formAberto, setFormAberto] = useState(false);
  const [editando, setEditando] = useState<Sprint | null>(null);
  const [form, setForm] = useState(FORM_VAZIO);
  const [erroForm, setErroForm] = useState("");

  const [encerrando, setEncerrando] = useState<Sprint | null>(null);
  const [destino, setDestino] = useState<"proxima" | "backlog">("backlog");

  const carregar = useCallback(async () => {
    try {
      setSprints(await sprintService.listar(projeto.id));
      setErro("");
    } catch (e) {
      setErro(mensagemDeErro(e));
    } finally {
      setCarregando(false);
    }
  }, [projeto.id]);

  useEffect(() => { carregar(); }, [carregar]);

  function abrirForm(sprint: Sprint | null) {
    setEditando(sprint);
    setErroForm("");
    setForm(sprint ? { nome: sprint.nome, objetivo: sprint.objetivo ?? "", data_inicio: sprint.data_inicio, data_fim: sprint.data_fim } : FORM_VAZIO);
    setFormAberto(true);
  }

  async function salvar(e: FormEvent) {
    e.preventDefault();
    setErroForm("");
    try {
      const dados = { nome: form.nome.trim(), objetivo: form.objetivo.trim() || null, data_inicio: form.data_inicio, data_fim: form.data_fim };
      if (editando) await sprintService.atualizar(editando.id, dados);
      else await sprintService.criar(projeto.id, dados);
      setFormAberto(false);
      avisar(editando ? "Sprint atualizada." : "Sprint criada.", "sucesso");
      carregar();
    } catch (err) {
      setErroForm(mensagemDeErro(err));
    }
  }

  async function ativar(s: Sprint) {
    try {
      await sprintService.ativar(s.id);
      avisar(`Sprint “${s.nome}” ativada.`, "sucesso");
      carregar();
    } catch (err) {
      avisar(mensagemDeErro(err), "erro"); // ex.: RN028, só uma sprint ativa
    }
  }

  async function encerrar(e: FormEvent) {
    e.preventDefault();
    if (!encerrando) return;
    try {
      await sprintService.encerrar(encerrando.id, destino);
      setEncerrando(null);
      avisar("Sprint encerrada.", "sucesso");
      carregar();
    } catch (err) {
      avisar(mensagemDeErro(err), "erro");
    }
  }

  // Abre o quadro já filtrado pela sprint escolhida.
  function verNoQuadro(s: Sprint) {
    try {
      localStorage.setItem(`gameboard:filtros:${projeto.id}`, JSON.stringify({ ...FILTROS_VAZIOS, sprint: String(s.id) }));
    } catch { /* ignora */ }
    router.push(`/projetos/${projeto.id}`);
  }

  if (carregando) return <Carregando />;

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-suave">Ciclos de trabalho do projeto. Só pode haver uma sprint ativa por vez e os períodos não se sobrepõem.</p>
        {gerencia && <Botao onClick={() => abrirForm(null)}>+ Nova sprint</Botao>}
      </div>
      {erro && <Alerta>{erro}</Alerta>}
      {sprints.length === 0 ? <Vazio>Nenhuma sprint criada ainda.</Vazio> : (
        <div className="grid gap-4 lg:grid-cols-2">
          {sprints.map((s) => {
            const pct = porcentagem(s.tarefas_concluidas, s.total_tarefas);
            const st = STATUS_SPRINT[s.status];
            return (
              <article key={s.id} className="cartao space-y-3 p-5">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h2 className="font-titulo text-lg font-semibold">{s.nome}</h2>
                    <p className="text-xs text-suave">{formatarData(s.data_inicio)} a {formatarData(s.data_fim)}</p>
                  </div>
                  <Selo classe={st.classe}>{st.rotulo}</Selo>
                </div>
                {s.objetivo && <p className="text-sm text-corpo"><span className="text-suave">Objetivo:</span> {s.objetivo}</p>}
                <div>
                  <div className="mb-1 flex justify-between text-xs text-suave">
                    <span>{s.tarefas_concluidas} de {s.total_tarefas} tarefas concluídas</span><span>{pct}%</span>
                  </div>
                  <BarraProgresso valor={pct} />
                </div>
                <div className="flex flex-wrap gap-2 pt-1">
                  <Botao variante="secundario" onClick={() => verNoQuadro(s)}>Ver no quadro</Botao>
                  {gerencia && s.status !== "encerrada" && <Botao variante="fantasma" onClick={() => abrirForm(s)}>Editar</Botao>}
                  {gerencia && s.status === "planejada" && <Botao variante="fantasma" onClick={() => ativar(s)}><Icone nome="play" tamanho={13} />Ativar</Botao>}
                  {gerencia && s.status === "ativa" && <Botao variante="fantasma" onClick={() => { setEncerrando(s); setDestino("backlog"); }}><Icone nome="stop" tamanho={13} />Encerrar</Botao>}
                </div>
              </article>
            );
          })}
        </div>
      )}

      <Modal aberto={formAberto} aoFechar={() => setFormAberto(false)} titulo={editando ? "Editar sprint" : "Nova sprint"}>
        <form onSubmit={salvar} className="space-y-4">
          {erroForm && <Alerta>{erroForm}</Alerta>}
          <Campo rotulo="Nome" required maxLength={150} value={form.nome} onChange={(e) => setForm({ ...form, nome: e.target.value })} placeholder="Sprint 1 – Protótipo jogável" />
          <AreaTexto rotulo="Objetivo" maxLength={300} value={form.objetivo} onChange={(e) => setForm({ ...form, objetivo: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Campo rotulo="Início" type="date" required value={form.data_inicio} onChange={(e) => setForm({ ...form, data_inicio: e.target.value })} />
            <Campo rotulo="Fim" type="date" required min={form.data_inicio || undefined} value={form.data_fim} onChange={(e) => setForm({ ...form, data_fim: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2">
            <Botao type="button" variante="fantasma" onClick={() => setFormAberto(false)}>Cancelar</Botao>
            <Botao type="submit">Salvar</Botao>
          </div>
        </form>
      </Modal>

      <Modal aberto={!!encerrando} aoFechar={() => setEncerrando(null)} titulo={`Encerrar “${encerrando?.nome ?? ""}”`}>
        <form onSubmit={encerrar} className="space-y-4">
          <p className="text-sm text-corpo">O que fazer com as tarefas não concluídas desta sprint? (RN029)</p>
          <Selecao value={destino} onChange={(e) => setDestino(e.target.value as "proxima" | "backlog")}>
            <option value="backlog">Voltar ao backlog (sem sprint)</option>
            <option value="proxima">Mover para a próxima sprint</option>
          </Selecao>
          <div className="flex justify-end gap-2">
            <Botao type="button" variante="fantasma" onClick={() => setEncerrando(null)}>Cancelar</Botao>
            <Botao type="submit" variante="perigo">Encerrar sprint</Botao>
          </div>
        </form>
      </Modal>
    </div>
  );
}
