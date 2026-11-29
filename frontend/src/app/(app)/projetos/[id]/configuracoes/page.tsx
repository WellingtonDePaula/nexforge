"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import { Alerta, AreaTexto, Botao, Campo, Carregando, Modal, Selecao, Selo } from "@/components/ui";
import { useAuth } from "@/contexts/AuthContext";
import { useProjeto } from "@/contexts/ProjetoContext";
import { useToast } from "@/contexts/ToastContext";
import { ESTADOS_COLUNA, PAPEIS, rotuloDe } from "@/lib/constantes";
import { mensagemDeErro } from "@/lib/http";
import { organizacaoService } from "@/services/organizacaoService";
import { projetoService } from "@/services/projetoService";
import type { Coluna, EstadoColuna, Papel, Usuario } from "@/types";

export default function PaginaConfiguracoes() {
  const { ehGerente } = useProjeto();
  if (!ehGerente) {
    return <Alerta tipo="info">Apenas gerentes (e o superadmin da organização) administram o projeto, o quadro e os membros.</Alerta>;
  }
  return (
    <div className="space-y-8">
      <DadosProjeto />
      <Membros />
      <Colunas />
    </div>
  );
}

function Secao({ titulo, descricao, children }: { titulo: string; descricao?: string; children: React.ReactNode }) {
  return (
    <section className="cartao p-5">
      <h2 className="font-titulo text-lg font-semibold">{titulo}</h2>
      {descricao && <p className="mb-4 text-sm text-suave">{descricao}</p>}
      {children}
    </section>
  );
}

/* ------------------------------ Dados do projeto ------------------------------ */

function DadosProjeto() {
  const { projeto, recarregar } = useProjeto();
  const { avisar } = useToast();
  const [form, setForm] = useState({ nome: projeto.nome, descricao: projeto.descricao ?? "", data_inicio: projeto.data_inicio ?? "", data_termino: projeto.data_termino ?? "" });
  const [erro, setErro] = useState("");

  async function salvar(e: FormEvent) {
    e.preventDefault();
    setErro("");
    try {
      await projetoService.atualizar(projeto.id, {
        nome: form.nome.trim(), descricao: form.descricao.trim() || null,
        data_inicio: form.data_inicio || null, data_termino: form.data_termino || null,
      });
      avisar("Projeto atualizado.", "sucesso");
      recarregar();
    } catch (err) {
      setErro(mensagemDeErro(err));
    }
  }

  async function alternarArquivo() {
    const arquivar = !projeto.arquivado;
    if (arquivar && !confirm("Arquivar o projeto? Ele ficará somente para consulta (nenhum dado é removido).")) return;
    try {
      await (arquivar ? projetoService.arquivar(projeto.id) : projetoService.desarquivar(projeto.id));
      avisar(arquivar ? "Projeto arquivado." : "Projeto reativado.", "sucesso");
      recarregar();
    } catch (err) {
      avisar(mensagemDeErro(err), "erro");
    }
  }

  return (
    <Secao titulo="Dados do projeto">
      <form onSubmit={salvar} className="space-y-4">
        {erro && <Alerta>{erro}</Alerta>}
        <Campo rotulo="Nome" required maxLength={150} disabled={projeto.arquivado} value={form.nome} onChange={(e) => setForm({ ...form, nome: e.target.value })} />
        <AreaTexto rotulo="Descrição" disabled={projeto.arquivado} value={form.descricao} onChange={(e) => setForm({ ...form, descricao: e.target.value })} />
        <div className="grid gap-3 sm:grid-cols-2">
          <Campo rotulo="Início" type="date" disabled={projeto.arquivado} value={form.data_inicio} onChange={(e) => setForm({ ...form, data_inicio: e.target.value })} />
          <Campo rotulo="Término previsto" type="date" min={form.data_inicio || undefined} disabled={projeto.arquivado} value={form.data_termino} onChange={(e) => setForm({ ...form, data_termino: e.target.value })} />
        </div>
        <div className="flex flex-wrap justify-between gap-2">
          <Botao type="button" variante={projeto.arquivado ? "secundario" : "perigo"} onClick={alternarArquivo}>
            {projeto.arquivado ? "Reativar projeto" : "Arquivar projeto"}
          </Botao>
          {!projeto.arquivado && <Botao type="submit">Salvar alterações</Botao>}
        </div>
      </form>
    </Secao>
  );
}

/* ---------------------------------- Membros ---------------------------------- */

function Membros() {
  const { projeto, membros, recarregar } = useProjeto();
  const { usuario } = useAuth();
  const { avisar } = useToast();
  const [aberto, setAberto] = useState(false);
  const [candidatos, setCandidatos] = useState<Usuario[]>([]);
  const [erroLista, setErroLista] = useState("");
  const [novo, setNovo] = useState({ usuarioId: "", papel: "membro" as Papel });
  const bloqueado = projeto.arquivado;

  async function abrir() {
    setAberto(true);
    setErroLista("");
    try {
      const todos = await organizacaoService.listarUsuarios(projeto.organizacao_id);
      // RN016: só usuários da organização; esconde quem já é membro e quem está inativo.
      setCandidatos(todos.filter((u) => u.ativo && !membros.some((m) => m.usuario.id === u.id)));
    } catch (err) {
      setCandidatos([]);
      setErroLista(mensagemDeErro(err));
    }
  }

  async function adicionar(e: FormEvent) {
    e.preventDefault();
    try {
      await projetoService.adicionarMembro(projeto.id, Number(novo.usuarioId), novo.papel);
      setAberto(false);
      setNovo({ usuarioId: "", papel: "membro" });
      avisar("Membro adicionado.", "sucesso");
      recarregar();
    } catch (err) {
      avisar(mensagemDeErro(err), "erro");
    }
  }

  async function executar(fn: () => Promise<unknown>, ok: string) {
    try { await fn(); avisar(ok, "sucesso"); recarregar(); } catch (err) { avisar(mensagemDeErro(err), "erro"); }
  }

  return (
    <Secao titulo="Membros" descricao="Gerente administra o projeto; membro cria e edita tarefas; observador apenas visualiza e comenta.">
      <ul className="divide-y divide-borda">
        {membros.map((m) => (
          <li key={m.id} className="flex flex-wrap items-center justify-between gap-3 py-2.5">
            <span className="text-sm">{m.usuario.nome}{m.usuario.id === usuario?.id && <span className="ml-2 text-xs text-fraco">(você)</span>}</span>
            <div className="flex items-center gap-2">
              <select aria-label={`Papel de ${m.usuario.nome}`} className="campo !w-auto py-1" value={m.papel} disabled={bloqueado}
                onChange={(e) => executar(() => projetoService.alterarPapel(projeto.id, m.id, e.target.value as Papel), "Papel atualizado.")}>
                {PAPEIS.map((p) => <option key={p.valor} value={p.valor}>{p.rotulo}</option>)}
              </select>
              <button disabled={bloqueado} className="text-xs text-red-300 hover:underline disabled:opacity-40"
                onClick={() => confirm(`Remover ${m.usuario.nome} do projeto?`) && executar(() => projetoService.removerMembro(projeto.id, m.id), "Membro removido.")}>
                remover
              </button>
            </div>
          </li>
        ))}
      </ul>
      {!bloqueado && <Botao className="mt-4" variante="secundario" onClick={abrir}>+ Adicionar membro</Botao>}

      <Modal aberto={aberto} aoFechar={() => setAberto(false)} titulo="Adicionar membro">
        <form onSubmit={adicionar} className="space-y-4">
          {erroLista && <Alerta>{erroLista}</Alerta>}
          <Selecao rotulo="Usuário da organização" required value={novo.usuarioId} onChange={(e) => setNovo({ ...novo, usuarioId: e.target.value })}>
            <option value="">Selecione...</option>
            {candidatos.map((u) => <option key={u.id} value={u.id}>{u.nome} ({u.email})</option>)}
          </Selecao>
          <Selecao rotulo="Papel" value={novo.papel} onChange={(e) => setNovo({ ...novo, papel: e.target.value as Papel })}>
            {PAPEIS.map((p) => <option key={p.valor} value={p.valor}>{p.rotulo}</option>)}
          </Selecao>
          <div className="flex justify-end gap-2">
            <Botao type="button" variante="fantasma" onClick={() => setAberto(false)}>Cancelar</Botao>
            <Botao type="submit" disabled={!novo.usuarioId}>Adicionar</Botao>
          </div>
        </form>
      </Modal>
    </Secao>
  );
}

/* ---------------------------------- Colunas ---------------------------------- */

const COLUNA_VAZIA = { nome: "", tipo_estado: "pendente" as EstadoColuna, limite_wip: "", posicao: "" };

function Colunas() {
  const { projeto } = useProjeto();
  const { avisar } = useToast();
  const [colunas, setColunas] = useState<Coluna[] | null>(null);
  const [aberto, setAberto] = useState(false);
  const [editando, setEditando] = useState<Coluna | null>(null);
  const [form, setForm] = useState(COLUNA_VAZIA);
  const [erro, setErro] = useState("");
  const bloqueado = projeto.arquivado;

  const carregar = useCallback(() => projetoService.listarColunas(projeto.id).then(setColunas).catch((e) => avisar(mensagemDeErro(e), "erro")), [projeto.id, avisar]);
  useEffect(() => { carregar(); }, [carregar]);

  function abrir(c: Coluna | null) {
    setEditando(c);
    setErro("");
    setForm(c ? { nome: c.nome, tipo_estado: c.tipo_estado, limite_wip: c.limite_wip?.toString() ?? "", posicao: String(c.posicao) } : COLUNA_VAZIA);
    setAberto(true);
  }

  async function salvar(e: FormEvent) {
    e.preventDefault();
    setErro("");
    const dados = {
      nome: form.nome.trim(), tipo_estado: form.tipo_estado,
      limite_wip: form.limite_wip ? Number(form.limite_wip) : null,
      ...(form.posicao ? { posicao: Number(form.posicao) } : {}),
    };
    try {
      if (editando) await projetoService.atualizarColuna(editando.id, dados);
      else await projetoService.criarColuna(projeto.id, dados);
      setAberto(false);
      avisar("Coluna salva.", "sucesso");
      carregar();
    } catch (err) {
      setErro(mensagemDeErro(err)); // ex.: RN026 (precisa ter uma coluna concluída)
    }
  }

  async function remover(c: Coluna) {
    if (!confirm(`Remover a coluna “${c.nome}”? Ela precisa estar vazia (RN025).`)) return;
    try { await projetoService.removerColuna(c.id); avisar("Coluna removida.", "sucesso"); carregar(); }
    catch (err) { avisar(mensagemDeErro(err), "erro"); }
  }

  return (
    <Secao titulo="Colunas do quadro" descricao="A coluna indica o estado da tarefa. O tipo de estado define quando uma tarefa é considerada concluída; o limite WIP restringe tarefas simultâneas.">
      {!colunas ? <Carregando /> : (
        <ul className="divide-y divide-borda">
          {colunas.map((c) => (
            <li key={c.id} className="flex flex-wrap items-center justify-between gap-3 py-2.5">
              <div className="flex items-center gap-3 text-sm">
                <span className="w-6 text-center text-fraco">{c.posicao}</span>
                <strong>{c.nome}</strong>
                <Selo>{rotuloDe(ESTADOS_COLUNA, c.tipo_estado)}</Selo>
                {c.limite_wip !== null && <Selo classe="bg-amber-500/15 text-amber-300 ring-amber-500/30">WIP {c.limite_wip}</Selo>}
              </div>
              {!bloqueado && (
                <div className="flex gap-3 text-xs">
                  <button className="text-corpo hover:text-texto" onClick={() => abrir(c)}>editar</button>
                  <button className="text-red-300 hover:underline" onClick={() => remover(c)}>remover</button>
                </div>
              )}
            </li>
          ))}
        </ul>
      )}
      {!bloqueado && <Botao className="mt-4" variante="secundario" onClick={() => abrir(null)}>+ Nova coluna</Botao>}

      <Modal aberto={aberto} aoFechar={() => setAberto(false)} titulo={editando ? "Editar coluna" : "Nova coluna"}>
        <form onSubmit={salvar} className="space-y-4">
          {erro && <Alerta>{erro}</Alerta>}
          <Campo rotulo="Nome" required maxLength={80} value={form.nome} onChange={(e) => setForm({ ...form, nome: e.target.value })} />
          <Selecao rotulo="Tipo de estado" value={form.tipo_estado} onChange={(e) => setForm({ ...form, tipo_estado: e.target.value as EstadoColuna })}>
            {ESTADOS_COLUNA.map((s) => <option key={s.valor} value={s.valor}>{s.rotulo}</option>)}
          </Selecao>
          <div className="grid grid-cols-2 gap-3">
            <Campo rotulo="Limite WIP (opcional)" type="number" min={1} value={form.limite_wip} onChange={(e) => setForm({ ...form, limite_wip: e.target.value })} />
            <Campo rotulo="Posição" type="number" min={1} placeholder="Última" value={form.posicao} onChange={(e) => setForm({ ...form, posicao: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2">
            <Botao type="button" variante="fantasma" onClick={() => setAberto(false)}>Cancelar</Botao>
            <Botao type="submit">Salvar</Botao>
          </div>
        </form>
      </Modal>
    </Secao>
  );
}
