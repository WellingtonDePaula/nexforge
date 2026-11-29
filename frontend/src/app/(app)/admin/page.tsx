"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import { Icone } from "@/components/Icone";
import { Alerta, Botao, Campo, Carregando, Selo } from "@/components/ui";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import { formatarData } from "@/lib/formatar";
import { mensagemDeErro } from "@/lib/http";
import { adminService } from "@/services/adminService";
import { classificacaoService } from "@/services/classificacaoService";
import { organizacaoService } from "@/services/organizacaoService";
import type { Area, Etiqueta, Organizacao, OrganizacaoAdmin, Usuario } from "@/types";

function Secao({ titulo, descricao, children }: { titulo: string; descricao?: string; children: React.ReactNode }) {
  return (
    <section className="cartao p-5">
      <h2 className="font-titulo text-lg font-semibold">{titulo}</h2>
      {descricao && <p className="mb-4 text-sm text-suave">{descricao}</p>}
      {children}
    </section>
  );
}

export default function PaginaAdmin() {
  const { usuario, organizacao } = useAuth();
  if (!usuario?.superadmin) return <Alerta>Acesso restrito ao superadmin.</Alerta>;
  if (!organizacao) return <Alerta tipo="info">Você ainda não pertence a nenhuma organização.</Alerta>;
  return (
    <div className="space-y-8">
      <div>
        <h1 className="titulo-pagina">Administração</h1>
        <p className="text-sm text-suave">Organização: {organizacao.nome}</p>
      </div>
      <BlocoOrganizacao organizacao={organizacao} />
      <BlocoUsuarios organizacao={organizacao} />
      <BlocoClassificacao organizacao={organizacao} />
      <BlocoArquivamento organizacao={organizacao} />
    </div>
  );
}

/* ------------------------------ Organização ------------------------------ */

function BlocoOrganizacao({ organizacao }: { organizacao: Organizacao }) {
  const { avisar } = useToast();
  const [dados, setDados] = useState<OrganizacaoAdmin | null>(null);
  const [erro, setErro] = useState("");

  useEffect(() => {
    setDados(null);
    organizacaoService.obterAdmin(organizacao.id).then(setDados).catch((e) => setErro(mensagemDeErro(e)));
  }, [organizacao.id]);

  async function regenerar() {
    if (!confirm("Gerar um novo código de convite? O código atual deixará de funcionar.")) return;
    try { setDados(await organizacaoService.regenerarCodigo(organizacao.id)); avisar("Novo código gerado.", "sucesso"); }
    catch (e) { avisar(mensagemDeErro(e), "erro"); }
  }

  return (
    <Secao titulo="Código de convite" descricao="Novos usuários usam este código no cadastro para entrar na organização.">
      {erro && <Alerta>{erro}</Alerta>}
      {!dados && !erro ? <Carregando /> : dados && (
        <div className="flex flex-wrap items-center gap-3">
          <code className="rounded-lg border border-borda bg-fundo px-4 py-2 text-lg font-semibold tracking-widest text-destaque-texto">{dados.codigo_convite}</code>
          <Botao variante="secundario" onClick={() => navigator.clipboard?.writeText(dados.codigo_convite).then(() => avisar("Código copiado.", "sucesso"))}>Copiar</Botao>
          <Botao variante="fantasma" onClick={regenerar}>Gerar novo código</Botao>
          <span className="text-xs text-fraco">Organização criada em {formatarData(dados.criado_em)}</span>
        </div>
      )}
    </Secao>
  );
}

/* -------------------------------- Usuários -------------------------------- */

function BlocoUsuarios({ organizacao }: { organizacao: Organizacao }) {
  const { usuario: eu } = useAuth();
  const { avisar } = useToast();
  const [usuarios, setUsuarios] = useState<Usuario[] | null>(null);
  const [erro, setErro] = useState("");
  const [vincularId, setVincularId] = useState("");

  const carregar = useCallback(() => {
    organizacaoService.listarUsuarios(organizacao.id).then(setUsuarios).catch((e) => setErro(mensagemDeErro(e)));
  }, [organizacao.id]);
  useEffect(() => { setUsuarios(null); carregar(); }, [carregar]);

  async function executar(fn: () => Promise<unknown>, ok: string) {
    try { await fn(); avisar(ok, "sucesso"); carregar(); } catch (e) { avisar(mensagemDeErro(e), "erro"); }
  }

  async function vincular(e: FormEvent) {
    e.preventDefault();
    await executar(() => organizacaoService.vincularUsuario(organizacao.id, Number(vincularId)), "Usuário vinculado.");
    setVincularId("");
  }

  return (
    <Secao titulo="Usuários da organização" descricao="Ative/desative usuários, remova-os da organização ou vincule usuários existentes (RN006).">
      {erro && <Alerta>{erro}</Alerta>}
      {!usuarios && !erro ? <Carregando /> : usuarios && (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="text-xs text-fraco">
              <tr><th className="py-2">Nome</th><th>Email</th><th>Situação</th><th /></tr>
            </thead>
            <tbody className="divide-y divide-borda">
              {usuarios.map((u) => (
                <tr key={u.id}>
                  <td className="py-2">{u.nome} {u.superadmin && <Selo classe="bg-destaque/15 text-destaque-texto ring-destaque/30">superadmin</Selo>}</td>
                  <td className="text-suave">{u.email}</td>
                  <td>{u.ativo ? <Selo classe="bg-emerald-500/15 text-emerald-300 ring-emerald-500/30">Ativo</Selo> : <Selo>Inativo</Selo>}</td>
                  <td className="space-x-3 text-right text-xs">
                    {u.id !== eu?.id && (
                      <>
                        <button className="text-corpo hover:text-texto"
                          onClick={() => executar(() => organizacaoService.atualizarUsuario(u.id, { ativo: !u.ativo }), u.ativo ? "Usuário desativado." : "Usuário ativado.")}>
                          {u.ativo ? "desativar" : "ativar"}
                        </button>
                        <button className="text-red-300 hover:underline"
                          onClick={() => confirm(`Remover ${u.nome} da organização?`) && executar(() => organizacaoService.removerUsuario(organizacao.id, u.id), "Usuário removido da organização.")}>
                          remover
                        </button>
                      </>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <form onSubmit={vincular} className="mt-4 flex items-end gap-2">
        <div className="w-56"><Campo rotulo="Vincular usuário (ID)" type="number" min={1} required value={vincularId} onChange={(e) => setVincularId(e.target.value)} /></div>
        <Botao type="submit" variante="secundario">Vincular</Botao>
      </form>
    </Secao>
  );
}

/* ------------------------- Áreas e etiquetas ------------------------- */

function BlocoClassificacao({ organizacao }: { organizacao: Organizacao }) {
  const { avisar } = useToast();
  const [areas, setAreas] = useState<Area[]>([]);
  const [etiquetas, setEtiquetas] = useState<Etiqueta[]>([]);
  const [novaArea, setNovaArea] = useState({ nome: "", cor: "#7c5cff" });
  const [novaEtiqueta, setNovaEtiqueta] = useState({ nome: "", cor: "#38bdf8" });

  const carregar = useCallback(() => {
    classificacaoService.listarAreas(organizacao.id).then(setAreas).catch((e) => avisar(mensagemDeErro(e), "erro"));
    classificacaoService.listarEtiquetas(organizacao.id).then(setEtiquetas).catch((e) => avisar(mensagemDeErro(e), "erro"));
  }, [organizacao.id, avisar]);
  useEffect(() => { carregar(); }, [carregar]);

  async function executar(fn: () => Promise<unknown>, ok?: string) {
    try { await fn(); if (ok) avisar(ok, "sucesso"); carregar(); } catch (e) { avisar(mensagemDeErro(e), "erro"); }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <Secao titulo="Áreas" descricao="Uma área só pode ser excluída se não tiver tarefas; caso contrário, desative (RN020).">
        <ul className="divide-y divide-borda">
          {areas.map((a) => (
            <li key={a.id} className="flex items-center justify-between py-2 text-sm">
              <span className={`flex items-center gap-2 ${a.ativa ? "" : "text-fraco line-through"}`}>
                <span className="h-3 w-3 rounded-full" style={{ background: a.cor }} />{a.nome}
              </span>
              <span className="space-x-3 text-xs">
                <button className="text-corpo hover:text-texto" onClick={() => executar(() => classificacaoService.atualizarArea(a.id, { ativa: !a.ativa }))}>{a.ativa ? "desativar" : "ativar"}</button>
                <button className="text-red-300 hover:underline" onClick={() => confirm(`Excluir a área “${a.nome}”?`) && executar(() => classificacaoService.excluirArea(a.id), "Área excluída.")}>excluir</button>
              </span>
            </li>
          ))}
        </ul>
        <form className="mt-4 flex items-end gap-2" onSubmit={async (e) => {
          e.preventDefault();
          await executar(() => classificacaoService.criarArea({ organizacao_id: organizacao.id, nome: novaArea.nome.trim(), cor: novaArea.cor }), "Área criada.");
          setNovaArea({ ...novaArea, nome: "" });
        }}>
          <div className="flex-1"><Campo rotulo="Nova área" required maxLength={80} value={novaArea.nome} onChange={(e) => setNovaArea({ ...novaArea, nome: e.target.value })} placeholder="Ex.: Level Design" /></div>
          <input type="color" aria-label="Cor da área" value={novaArea.cor} onChange={(e) => setNovaArea({ ...novaArea, cor: e.target.value })} className="h-9 w-12 cursor-pointer rounded border border-borda bg-transparent" />
          <Botao type="submit" variante="secundario">Criar</Botao>
        </form>
      </Secao>

      <Secao titulo="Etiquetas" descricao="Etiquetas livres usadas para classificar tarefas (ex.: UI, Fase 2, Chefe final).">
        <ul className="divide-y divide-borda">
          {etiquetas.map((t) => (
            <li key={t.id} className="flex items-center justify-between py-2 text-sm">
              <span className="flex items-center gap-2"><span className="h-3 w-3 rounded-full" style={{ background: t.cor }} />{t.nome}</span>
              <button className="text-xs text-red-300 hover:underline" onClick={() => confirm(`Excluir a etiqueta “${t.nome}”?`) && executar(() => classificacaoService.excluirEtiqueta(t.id), "Etiqueta excluída.")}>excluir</button>
            </li>
          ))}
        </ul>
        <form className="mt-4 flex items-end gap-2" onSubmit={async (e) => {
          e.preventDefault();
          await executar(() => classificacaoService.criarEtiqueta({ organizacao_id: organizacao.id, nome: novaEtiqueta.nome.trim(), cor: novaEtiqueta.cor }), "Etiqueta criada.");
          setNovaEtiqueta({ ...novaEtiqueta, nome: "" });
        }}>
          <div className="flex-1"><Campo rotulo="Nova etiqueta" required maxLength={80} value={novaEtiqueta.nome} onChange={(e) => setNovaEtiqueta({ ...novaEtiqueta, nome: e.target.value })} placeholder="Ex.: Chefe final" /></div>
          <input type="color" aria-label="Cor da etiqueta" value={novaEtiqueta.cor} onChange={(e) => setNovaEtiqueta({ ...novaEtiqueta, cor: e.target.value })} className="h-9 w-12 cursor-pointer rounded border border-borda bg-transparent" />
          <Botao type="submit" variante="secundario">Criar</Botao>
        </form>
      </Secao>
    </div>
  );
}

/* --------------------- Exportação e arquivamento anual --------------------- */

function BlocoArquivamento({ organizacao }: { organizacao: Organizacao }) {
  const { avisar } = useToast();
  const anoAtual = new Date().getFullYear();
  const [ano, setAno] = useState(String(anoAtual));
  const [ocupado, setOcupado] = useState(false);
  const [resultado, setResultado] = useState<Record<string, unknown> | null>(null);

  async function exportar(formato: "csv" | "json") {
    try { await adminService.exportar(Number(ano), formato, organizacao.id); }
    catch (e) { avisar(mensagemDeErro(e), "erro"); }
  }

  async function arquivar() {
    if (!confirm(`Mover para o banco histórico as tarefas concluídas/arquivadas de ${ano}? Tarefas abertas permanecem. Recomenda-se exportar antes.`)) return;
    setOcupado(true);
    try {
      setResultado(await adminService.arquivarAno(Number(ano), organizacao.id));
      avisar("Arquivamento concluído.", "sucesso");
    } catch (e) {
      avisar(mensagemDeErro(e), "erro");
    } finally {
      setOcupado(false);
    }
  }

  return (
    <Secao titulo="Exportação e arquivamento anual" descricao="Baixe as tarefas de um ano ou mova as concluídas/arquivadas para o banco histórico.">
      <div className="flex flex-wrap items-end gap-3">
        <div className="w-32"><Campo rotulo="Ano" type="number" min={2000} max={2100} value={ano} onChange={(e) => setAno(e.target.value)} /></div>
        <Botao variante="secundario" onClick={() => exportar("csv")}><Icone nome="baixar" />Exportar CSV</Botao>
        <Botao variante="secundario" onClick={() => exportar("json")}><Icone nome="baixar" />Exportar JSON</Botao>
        <Botao variante="perigo" carregando={ocupado} onClick={arquivar}>Arquivar ano</Botao>
      </div>
      {resultado && (
        <pre className="mt-4 overflow-x-auto rounded-lg border border-borda bg-fundo p-3 text-xs text-corpo">{JSON.stringify(resultado, null, 2)}</pre>
      )}
    </Secao>
  );
}
