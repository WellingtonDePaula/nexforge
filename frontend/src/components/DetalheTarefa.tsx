"use client";

import { FormEvent, ReactNode, useCallback, useEffect, useState } from "react";
import { Icone } from "@/components/Icone";
import { Alerta, Botao, Campo, Carregando, Modal, Selecao, Selo } from "@/components/ui";
import { useAuth } from "@/contexts/AuthContext";
import { useProjeto } from "@/contexts/ProjetoContext";
import { useToast } from "@/contexts/ToastContext";
import { PRIORIDADES, TIPOS_ANEXO, TIPOS_TAREFA, rotuloDe } from "@/lib/constantes";
import { estaAtrasada, formatarData, formatarDataHora } from "@/lib/formatar";
import { mensagemDeErro } from "@/lib/http";
import { tarefaService } from "@/services/tarefaService";
import type { Anexo, Coluna, Comentario, RegistroHistorico, Sprint, Tarefa, TipoAnexo } from "@/types";

interface Props {
  tarefaId: number | null;
  aoFechar: () => void;
  aoEditar: (t: Tarefa) => void;
  /** Avisa o quadro que algo mudou (recarrega cartões). */
  aoMudar: () => void;
  colunas: Coluna[];
  sprints: Sprint[];
  todasTarefas: Tarefa[];
  /** Muda quando a tarefa foi editada fora do modal, para recarregar os dados. */
  versao?: number;
}

function Bloco({ titulo, children, acao }: { titulo: string; children: ReactNode; acao?: ReactNode }) {
  return (
    <section className="space-y-2">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold text-texto">{titulo}</h3>
        {acao}
      </div>
      {children}
    </section>
  );
}

function Info({ rotulo, children }: { rotulo: string; children: ReactNode }) {
  return (
    <div>
      <dt className="text-[11px] text-fraco">{rotulo}</dt>
      <dd className="mt-0.5 text-sm text-texto">{children}</dd>
    </div>
  );
}

export function DetalheTarefa({ tarefaId, aoFechar, aoEditar, aoMudar, colunas, sprints, todasTarefas, versao = 0 }: Props) {
  const { usuario } = useAuth();
  const { projeto, areas, ehGerente, podeEditar } = useProjeto();
  const { avisar } = useToast();

  const [tarefa, setTarefa] = useState<Tarefa | null>(null);
  const [comentarios, setComentarios] = useState<Comentario[]>([]);
  const [anexos, setAnexos] = useState<Anexo[]>([]);
  const [historico, setHistorico] = useState<RegistroHistorico[]>([]);
  const [erro, setErro] = useState("");

  const [texto, setTexto] = useState("");
  const [editandoId, setEditandoId] = useState<number | null>(null);
  const [textoEdicao, setTextoEdicao] = useState("");
  const [anexo, setAnexo] = useState<{ tipo: TipoAnexo; referencia: string; descricao: string }>({ tipo: "link", referencia: "", descricao: "" });
  const [bloqueadoraId, setBloqueadoraId] = useState("");

  const carregar = useCallback(async () => {
    if (tarefaId === null) return;
    try {
      const [t, c, a, h] = await Promise.all([
        tarefaService.obter(tarefaId), tarefaService.listarComentarios(tarefaId),
        tarefaService.listarAnexos(tarefaId), tarefaService.historico(tarefaId),
      ]);
      setTarefa(t); setComentarios(c); setAnexos(a); setHistorico(h); setErro("");
    } catch (e) {
      setErro(mensagemDeErro(e));
    }
  }, [tarefaId, versao]);

  useEffect(() => {
    setTarefa(null); setErro(""); setTexto(""); setEditandoId(null); setBloqueadoraId("");
    carregar();
  }, [carregar]);

  // Executa uma ação, recarrega os dados do modal e avisa o quadro.
  async function acao(fn: () => Promise<unknown>, sucesso?: string) {
    try {
      await fn();
      if (sucesso) avisar(sucesso, "sucesso");
      await carregar();
      aoMudar();
    } catch (e) {
      avisar(mensagemDeErro(e), "erro");
    }
  }

  const porId = (id: number) => todasTarefas.find((t) => t.id === id);
  const subtarefas = tarefa ? todasTarefas.filter((t) => t.tarefa_pai_id === tarefa.id && !t.arquivada) : [];
  const coluna = colunas.find((c) => c.id === tarefa?.coluna_id);
  const sprint = sprints.find((s) => s.id === tarefa?.sprint_id);
  const area = areas.find((a) => a.id === tarefa?.area_id);
  const prioridade = PRIORIDADES.find((p) => p.valor === tarefa?.prioridade);
  const candidatasBloqueio = todasTarefas.filter(
    (t) => t.id !== tarefa?.id && !t.arquivada && !tarefa?.bloqueadoras_ids.includes(t.id),
  );
  const editavel = podeEditar && !!tarefa && !tarefa.arquivada;
  const nomeDe = (campo: string, valor: string | null) => {
    if (valor === null) return "—";
    if (campo === "arquivada") return valor === "True" || valor === "true" ? "sim" : "não";
    return valor;
  };

  async function comentar(e: FormEvent) {
    e.preventDefault();
    if (!tarefa || !texto.trim()) return;
    await acao(() => tarefaService.comentar(tarefa.id, texto.trim()));
    setTexto("");
  }

  async function adicionarAnexo(e: FormEvent) {
    e.preventDefault();
    if (!tarefa) return;
    await acao(() => tarefaService.anexar(tarefa.id, {
      tipo: anexo.tipo, referencia: anexo.referencia.trim(), descricao: anexo.descricao.trim() || null,
    }), "Anexo adicionado.");
    setAnexo({ ...anexo, referencia: "", descricao: "" });
  }

  return (
    <Modal aberto={tarefaId !== null} aoFechar={aoFechar} titulo={tarefa ? `Tarefa #${tarefa.id}` : "Tarefa"} largo>
      {erro && <Alerta>{erro}</Alerta>}
      {!tarefa && !erro && <Carregando />}
      {tarefa && (
        <div className="grid gap-6 lg:grid-cols-[1fr_20rem]">
          {/* Coluna principal */}
          <div className="space-y-6">
            <div>
              <h2 className="text-xl font-semibold leading-snug">{tarefa.titulo}</h2>
              <div className="mt-2 flex flex-wrap gap-1.5">
                <Selo classe="bg-tinta/5 text-corpo ring-tinta/10">{rotuloDe(TIPOS_TAREFA, tarefa.tipo)}</Selo>
                {prioridade && <Selo classe={prioridade.classe}>{prioridade.rotulo}</Selo>}
                {tarefa.arquivada && <Selo>Arquivada</Selo>}
                {tarefa.concluida && <Selo classe="bg-emerald-500/15 text-emerald-300 ring-emerald-500/30">Concluída</Selo>}
              </div>
              <p className="mt-3 whitespace-pre-wrap text-sm text-corpo">{tarefa.descricao || <span className="text-fraco">Sem descrição.</span>}</p>
            </div>

            {editavel && (
              <div className="flex gap-2">
                <Botao variante="secundario" onClick={() => aoEditar(tarefa)}><Icone nome="editar" />Editar</Botao>
                <Botao variante="fantasma" onClick={() => {
                  if (confirm("Arquivar esta tarefa? Ela deixa o quadro, mas o histórico é preservado.")) {
                    acao(() => tarefaService.arquivar(tarefa.id), "Tarefa arquivada.").then(aoFechar);
                  }
                }}><Icone nome="arquivo" />Arquivar</Botao>
              </div>
            )}

            <dl className="grid grid-cols-2 gap-4 rounded-lg border border-borda p-4 sm:grid-cols-3">
              <Info rotulo="Coluna">{coluna?.nome ?? "—"}</Info>
              <Info rotulo="Área">
                {area ? <span className="inline-flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full" style={{ background: area.cor }} />{area.nome}</span> : "—"}
              </Info>
              <Info rotulo="Sprint">{sprint?.nome ?? "Backlog"}</Info>
              <Info rotulo="Estimativa">{tarefa.estimativa_horas !== null ? `${tarefa.estimativa_horas} h` : "—"}</Info>
              <Info rotulo="Data limite">
                <span className={estaAtrasada(tarefa.data_limite, tarefa.concluida) ? "font-medium text-red-400" : ""}>{formatarData(tarefa.data_limite)}</span>
              </Info>
              <Info rotulo="Conclusão">{formatarDataHora(tarefa.data_conclusao)}</Info>
              <Info rotulo="Responsáveis">{tarefa.responsaveis.length ? tarefa.responsaveis.map((u) => u.nome).join(", ") : "—"}</Info>
              <Info rotulo="Criada em">{formatarDataHora(tarefa.data_criacao)}</Info>
              <Info rotulo="Referência Unity">{tarefa.referencia_unity ? <code className="break-all text-xs text-sky-300">{tarefa.referencia_unity}</code> : "—"}</Info>
            </dl>

            {tarefa.etiquetas.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                {tarefa.etiquetas.map((e) => (
                  <span key={e.id} className="rounded px-2 py-0.5 text-xs font-medium" style={{ background: `${e.cor}66` }}>{e.nome}</span>
                ))}
              </div>
            )}

            {tarefa.tarefa_pai_id && (
              <p className="flex items-center gap-1.5 text-sm text-suave"><Icone nome="subtarefa" />Subtarefa de <strong className="text-texto">#{tarefa.tarefa_pai_id} {porId(tarefa.tarefa_pai_id)?.titulo}</strong></p>
            )}

            {subtarefas.length > 0 && (
              <Bloco titulo={`Subtarefas (${subtarefas.filter((s) => s.concluida).length}/${subtarefas.length} concluídas)`}>
                <ul className="space-y-1">
                  {subtarefas.map((s) => (
                    <li key={s.id} className="flex items-center gap-2 text-sm">
                      <Icone nome={s.concluida ? "check" : "circulo"} className={s.concluida ? "text-emerald-400" : "text-fraco"} />
                      <span className={s.concluida ? "text-fraco line-through" : ""}>#{s.id} {s.titulo}</span>
                    </li>
                  ))}
                </ul>
              </Bloco>
            )}

            <Bloco titulo="Dependências (esta tarefa é bloqueada por)">
              {tarefa.bloqueadoras_ids.length === 0 && <p className="text-sm text-fraco">Nenhuma dependência.</p>}
              <ul className="space-y-1">
                {tarefa.bloqueadoras_ids.map((id) => {
                  const b = porId(id);
                  return (
                    <li key={id} className="flex items-center justify-between gap-2 rounded-md bg-tinta/5 px-3 py-1.5 text-sm">
                      <span className="flex items-center gap-2"><Icone nome={b?.concluida ? "check" : "cadeado"} className={b?.concluida ? "text-emerald-400" : "text-red-400"} />#{id} {b?.titulo ?? ""}</span>
                      {editavel && <button className="text-xs text-red-300 hover:underline"
                        onClick={() => acao(() => tarefaService.removerDependencia(tarefa.id, id), "Dependência removida.")}>remover</button>}
                    </li>
                  );
                })}
              </ul>
              {editavel && (
                <div className="flex gap-2">
                  <Selecao aria-label="Tarefa bloqueadora" value={bloqueadoraId} onChange={(e) => setBloqueadoraId(e.target.value)}>
                    <option value="">Adicionar tarefa bloqueadora...</option>
                    {candidatasBloqueio.map((t) => <option key={t.id} value={t.id}>#{t.id} {t.titulo}</option>)}
                  </Selecao>
                  <Botao variante="secundario" disabled={!bloqueadoraId}
                    onClick={() => acao(() => tarefaService.adicionarDependencia(tarefa.id, Number(bloqueadoraId)), "Dependência adicionada.").then(() => setBloqueadoraId(""))}>
                    Adicionar
                  </Botao>
                </div>
              )}
            </Bloco>

            <Bloco titulo={`Anexos e referências (${anexos.length})`}>
              {anexos.length === 0 && <p className="text-sm text-fraco">Nenhum anexo. Use para links de commits, builds, imagens de referência e assets da Unity.</p>}
              <ul className="space-y-1.5">
                {anexos.map((a) => (
                  <li key={a.id} className="flex items-start justify-between gap-3 rounded-lg bg-tinta/5 px-3 py-2 text-sm">
                    <div className="min-w-0">
                      <Selo>{rotuloDe(TIPOS_ANEXO, a.tipo)}</Selo>{" "}
                      {/^https?:\/\//.test(a.referencia)
                        ? <a href={a.referencia} target="_blank" rel="noopener noreferrer" className="break-all text-sky-300 hover:underline">{a.referencia}</a>
                        : <code className="break-all text-xs text-sky-300">{a.referencia}</code>}
                      {a.descricao && <p className="text-xs text-suave">{a.descricao}</p>}
                      <p className="text-[11px] text-fraco">{a.autor.nome} · {formatarDataHora(a.criado_em)}</p>
                    </div>
                    {editavel && <button className="shrink-0 text-xs text-red-300 hover:underline"
                      onClick={() => acao(() => tarefaService.removerAnexo(a.id), "Anexo removido.")}>remover</button>}
                  </li>
                ))}
              </ul>
              {editavel && (
                <form onSubmit={adicionarAnexo} className="grid gap-2 sm:grid-cols-[10rem_1fr_auto]">
                  <Selecao aria-label="Tipo do anexo" value={anexo.tipo} onChange={(e) => setAnexo({ ...anexo, tipo: e.target.value as TipoAnexo })}>
                    {TIPOS_ANEXO.map((t) => <option key={t.valor} value={t.valor}>{t.rotulo}</option>)}
                  </Selecao>
                  <input className="campo" required maxLength={500} placeholder="URL ou caminho (ex.: Assets/Prefabs/Golem.prefab)"
                    value={anexo.referencia} onChange={(e) => setAnexo({ ...anexo, referencia: e.target.value })} aria-label="Referência" />
                  <Botao type="submit" variante="secundario">Anexar</Botao>
                  <input className="campo sm:col-span-3" maxLength={300} placeholder="Descrição curta (opcional)"
                    value={anexo.descricao} onChange={(e) => setAnexo({ ...anexo, descricao: e.target.value })} aria-label="Descrição do anexo" />
                </form>
              )}
            </Bloco>

            <Bloco titulo={`Comentários (${comentarios.length})`}>
              <ul className="space-y-2">
                {comentarios.map((c) => {
                  const meu = c.autor.id === usuario?.id;
                  const podeRemover = !projeto.arquivado && (meu || ehGerente);
                  return (
                    <li key={c.id} className="rounded-lg bg-tinta/5 px-3 py-2">
                      <div className="flex items-center justify-between text-xs text-suave">
                        <span><strong className="text-texto">{c.autor.nome}</strong> · {formatarDataHora(c.criado_em)}{c.editado && " · editado"}</span>
                        <span className="flex gap-3">
                          {meu && !projeto.arquivado && <button className="hover:text-texto" onClick={() => { setEditandoId(c.id); setTextoEdicao(c.texto); }}>editar</button>}
                          {podeRemover && <button className="text-red-300 hover:underline"
                            onClick={() => confirm("Remover este comentário?") && acao(() => tarefaService.removerComentario(c.id))}>remover</button>}
                        </span>
                      </div>
                      {editandoId === c.id ? (
                        <form className="mt-2 space-y-2" onSubmit={async (e) => {
                          e.preventDefault();
                          await acao(() => tarefaService.editarComentario(c.id, textoEdicao.trim()));
                          setEditandoId(null);
                        }}>
                          <textarea className="campo" value={textoEdicao} onChange={(e) => setTextoEdicao(e.target.value)} required maxLength={5000} />
                          <div className="flex gap-2">
                            <Botao type="submit">Salvar</Botao>
                            <Botao type="button" variante="fantasma" onClick={() => setEditandoId(null)}>Cancelar</Botao>
                          </div>
                        </form>
                      ) : <p className="mt-1 whitespace-pre-wrap text-sm">{c.texto}</p>}
                    </li>
                  );
                })}
              </ul>
              {!projeto.arquivado && (
                <form onSubmit={comentar} className="space-y-2">
                  <textarea className="campo" placeholder="Escreva um comentário..." value={texto} maxLength={5000}
                    onChange={(e) => setTexto(e.target.value)} aria-label="Novo comentário" />
                  <Botao type="submit" disabled={!texto.trim()}>Comentar</Botao>
                </form>
              )}
            </Bloco>
          </div>

          {/* Histórico (RN047: somente leitura) */}
          <aside className="space-y-2 lg:border-l lg:border-borda lg:pl-5">
            <h3 className="text-sm font-semibold text-texto">Histórico</h3>
            {historico.length === 0 && <p className="text-sm text-fraco">Sem alterações registradas.</p>}
            <ol className="space-y-3">
              {[...historico].reverse().map((h) => (
                <li key={h.id} className="border-l-2 border-destaque/50 pl-3 text-sm">
                  <p className="text-xs text-fraco">{formatarDataHora(h.criado_em)} · {h.usuario.nome}</p>
                  <p><span className="text-suave">{h.campo}:</span> {nomeDe(h.campo, h.valor_anterior)} &rarr; <strong>{nomeDe(h.campo, h.valor_novo)}</strong></p>
                  {h.justificativa && <p className="text-xs italic text-amber-300">“{h.justificativa}”</p>}
                </li>
              ))}
            </ol>
          </aside>
        </div>
      )}
    </Modal>
  );
}
