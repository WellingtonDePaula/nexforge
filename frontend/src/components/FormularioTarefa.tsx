"use client";

import { FormEvent, useEffect, useState } from "react";
import { Alerta, AreaTexto, Botao, Campo, Modal, Selecao } from "@/components/ui";
import { useProjeto } from "@/contexts/ProjetoContext";
import { PRIORIDADES, TIPOS_TAREFA } from "@/lib/constantes";
import { mensagemDeErro } from "@/lib/http";
import { tarefaService } from "@/services/tarefaService";
import type { Coluna, DadosTarefa, Prioridade, Sprint, Tarefa, TipoTarefa } from "@/types";

interface Props {
  aberto: boolean;
  aoFechar: () => void;
  /** Se informada, o formulário edita; senão, cria. */
  tarefa?: Tarefa | null;
  colunaInicialId?: number | null;
  colunas: Coluna[];
  sprints: Sprint[];
  todasTarefas: Tarefa[];
  aoSalvar: (t: Tarefa) => void;
}

const VAZIO = {
  titulo: "", descricao: "", tipo: "funcionalidade" as TipoTarefa, prioridade: "media" as Prioridade,
  coluna_id: "", area_id: "", sprint_id: "", estimativa_horas: "", data_limite: "", referencia_unity: "",
  tarefa_pai_id: "", responsaveis_ids: [] as number[], etiquetas_ids: [] as number[],
};

export function FormularioTarefa({ aberto, aoFechar, tarefa, colunaInicialId, colunas, sprints, todasTarefas, aoSalvar }: Props) {
  const { projeto, membros, areas, etiquetas } = useProjeto();
  const [form, setForm] = useState(VAZIO);
  const [erro, setErro] = useState("");
  const [enviando, setEnviando] = useState(false);

  // Reinicia o formulário sempre que abrir.
  useEffect(() => {
    if (!aberto) return;
    setErro("");
    if (tarefa) {
      setForm({
        titulo: tarefa.titulo, descricao: tarefa.descricao ?? "", tipo: tarefa.tipo, prioridade: tarefa.prioridade,
        coluna_id: String(tarefa.coluna_id), area_id: String(tarefa.area_id), sprint_id: tarefa.sprint_id ? String(tarefa.sprint_id) : "",
        estimativa_horas: tarefa.estimativa_horas?.toString() ?? "", data_limite: tarefa.data_limite ?? "",
        referencia_unity: tarefa.referencia_unity ?? "", tarefa_pai_id: tarefa.tarefa_pai_id ? String(tarefa.tarefa_pai_id) : "",
        responsaveis_ids: tarefa.responsaveis.map((u) => u.id), etiquetas_ids: tarefa.etiquetas.map((e) => e.id),
      });
    } else {
      setForm({ ...VAZIO, coluna_id: colunaInicialId ? String(colunaInicialId) : "" });
    }
  }, [aberto, tarefa, colunaInicialId]);

  const alternar = (campo: "responsaveis_ids" | "etiquetas_ids", id: number) =>
    setForm((f) => ({ ...f, [campo]: f[campo].includes(id) ? f[campo].filter((x) => x !== id) : [...f[campo], id] }));

  // RN033: só gerentes e membros podem ser responsáveis (observadores não).
  const candidatos = membros.filter((m) => m.papel !== "observador");
  const areasAtivas = areas.filter((a) => a.ativa || a.id === tarefa?.area_id);
  const sprintsDisponiveis = sprints.filter((s) => s.status !== "encerrada" || s.id === tarefa?.sprint_id);
  const possiveisPais = todasTarefas.filter((t) => t.id !== tarefa?.id && !t.arquivada && !t.tarefa_pai_id);

  async function enviar(e: FormEvent) {
    e.preventDefault();
    setErro("");
    if (!form.area_id) return setErro("Escolha a área da tarefa.");
    setEnviando(true);
    const dados: DadosTarefa = {
      titulo: form.titulo.trim(),
      descricao: form.descricao.trim() || null,
      tipo: form.tipo,
      prioridade: form.prioridade,
      area_id: Number(form.area_id),
      sprint_id: form.sprint_id ? Number(form.sprint_id) : null,
      estimativa_horas: form.estimativa_horas ? Number(form.estimativa_horas) : null,
      data_limite: form.data_limite || null,
      referencia_unity: form.referencia_unity.trim() || null,
      tarefa_pai_id: form.tarefa_pai_id ? Number(form.tarefa_pai_id) : null,
      responsaveis_ids: form.responsaveis_ids,
      etiquetas_ids: form.etiquetas_ids,
    };
    try {
      let salva: Tarefa;
      if (tarefa) {
        salva = await tarefaService.atualizar(tarefa.id, dados);
      } else {
        // RN034: sem coluna informada, a API usa a primeira coluna (Backlog).
        salva = await tarefaService.criar(projeto.id, { ...dados, coluna_id: form.coluna_id ? Number(form.coluna_id) : null });
      }
      aoSalvar(salva);
    } catch (err) {
      setErro(mensagemDeErro(err));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <Modal aberto={aberto} aoFechar={aoFechar} titulo={tarefa ? `Editar tarefa #${tarefa.id}` : "Nova tarefa"} largo>
      <form onSubmit={enviar} className="space-y-4">
        {erro && <Alerta>{erro}</Alerta>}
        <Campo rotulo="Título" required maxLength={200} value={form.titulo} autoFocus
          onChange={(e) => setForm({ ...form, titulo: e.target.value })} placeholder='Ex.: "Implementar pulo duplo do jogador"' />
        <AreaTexto rotulo="Descrição" value={form.descricao} onChange={(e) => setForm({ ...form, descricao: e.target.value })} />

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Selecao rotulo="Tipo" value={form.tipo} onChange={(e) => setForm({ ...form, tipo: e.target.value as TipoTarefa })}>
            {TIPOS_TAREFA.map((t) => <option key={t.valor} value={t.valor}>{t.rotulo}</option>)}
          </Selecao>
          <Selecao rotulo="Prioridade" value={form.prioridade} onChange={(e) => setForm({ ...form, prioridade: e.target.value as Prioridade })}>
            {PRIORIDADES.map((p) => <option key={p.valor} value={p.valor}>{p.rotulo}</option>)}
          </Selecao>
          <Selecao rotulo="Área *" value={form.area_id} onChange={(e) => setForm({ ...form, area_id: e.target.value })} required>
            <option value="">Selecione...</option>
            {areasAtivas.map((a) => <option key={a.id} value={a.id}>{a.nome}</option>)}
          </Selecao>
          {!tarefa ? (
            <Selecao rotulo="Coluna" value={form.coluna_id} onChange={(e) => setForm({ ...form, coluna_id: e.target.value })}>
              <option value="">Primeira coluna (Backlog)</option>
              {colunas.map((c) => <option key={c.id} value={c.id}>{c.nome}</option>)}
            </Selecao>
          ) : (
            <Selecao rotulo="Coluna (arraste no quadro)" value={form.coluna_id} disabled>
              {colunas.map((c) => <option key={c.id} value={c.id}>{c.nome}</option>)}
            </Selecao>
          )}
          <Selecao rotulo="Sprint" value={form.sprint_id} onChange={(e) => setForm({ ...form, sprint_id: e.target.value })}>
            <option value="">Sem sprint (backlog)</option>
            {sprintsDisponiveis.map((s) => <option key={s.id} value={s.id}>{s.nome}</option>)}
          </Selecao>
          <Campo rotulo="Estimativa (horas)" type="number" min={0} step="0.5" value={form.estimativa_horas}
            onChange={(e) => setForm({ ...form, estimativa_horas: e.target.value })} />
          <Campo rotulo="Data limite" type="date" value={form.data_limite} onChange={(e) => setForm({ ...form, data_limite: e.target.value })} />
          <Selecao rotulo="Tarefa pai (subtarefa de)" value={form.tarefa_pai_id} onChange={(e) => setForm({ ...form, tarefa_pai_id: e.target.value })}>
            <option value="">Nenhuma</option>
            {possiveisPais.map((t) => <option key={t.id} value={t.id}>#{t.id} {t.titulo}</option>)}
          </Selecao>
        </div>

        <Campo rotulo="Referência Unity (cena, prefab ou asset)" maxLength={300} placeholder="Assets/Scenes/Fase2.unity"
          value={form.referencia_unity} onChange={(e) => setForm({ ...form, referencia_unity: e.target.value })} />

        <fieldset>
          <legend className="rotulo">Responsáveis</legend>
          <div className="flex flex-wrap gap-2">
            {candidatos.length === 0 && <span className="text-sm text-fraco">Nenhum membro elegível no projeto.</span>}
            {candidatos.map((m) => {
              const marcado = form.responsaveis_ids.includes(m.usuario.id);
              return (
                <button type="button" key={m.id} onClick={() => alternar("responsaveis_ids", m.usuario.id)} aria-pressed={marcado}
                  className={`rounded-full border px-3 py-1 text-sm transition ${marcado ? "border-destaque bg-destaque/15 text-texto" : "border-borda text-corpo hover:border-destaque/50"}`}>
                  {m.usuario.nome}
                </button>
              );
            })}
          </div>
        </fieldset>

        <fieldset>
          <legend className="rotulo">Etiquetas</legend>
          <div className="flex flex-wrap gap-2">
            {etiquetas.length === 0 && <span className="text-sm text-fraco">Nenhuma etiqueta cadastrada na organização.</span>}
            {etiquetas.map((et) => {
              const marcado = form.etiquetas_ids.includes(et.id);
              return (
                <button type="button" key={et.id} onClick={() => alternar("etiquetas_ids", et.id)} aria-pressed={marcado}
                  className={`rounded-full border px-3 py-1 text-sm transition ${marcado ? "text-texto" : "border-borda text-corpo"}`}
                  style={marcado ? { background: `${et.cor}66`, borderColor: et.cor } : undefined}>
                  {et.nome}
                </button>
              );
            })}
          </div>
        </fieldset>

        <div className="flex justify-end gap-2 pt-2">
          <Botao type="button" variante="fantasma" onClick={aoFechar}>Cancelar</Botao>
          <Botao type="submit" carregando={enviando}>{tarefa ? "Salvar alterações" : "Criar tarefa"}</Botao>
        </div>
      </form>
    </Modal>
  );
}
