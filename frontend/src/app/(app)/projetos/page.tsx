"use client";

import Link from "next/link";
import { FormEvent, useCallback, useEffect, useState } from "react";
import { Alerta, Botao, Campo, AreaTexto, Carregando, Modal, Selo, Vazio } from "@/components/ui";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import { formatarData } from "@/lib/formatar";
import { mensagemDeErro } from "@/lib/http";
import { projetoService } from "@/services/projetoService";
import type { Projeto } from "@/types";

export default function PaginaProjetos() {
  const { organizacao } = useAuth();
  const { avisar } = useToast();
  const [projetos, setProjetos] = useState<Projeto[]>([]);
  const [arquivados, setArquivados] = useState(false);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState("");
  const [modal, setModal] = useState(false);

  const carregar = useCallback(async () => {
    setCarregando(true);
    setErro("");
    try {
      setProjetos(await projetoService.listar(arquivados));
    } catch (e) {
      setErro(mensagemDeErro(e));
    } finally {
      setCarregando(false);
    }
  }, [arquivados]);

  useEffect(() => { carregar(); }, [carregar]);

  const visiveis = organizacao ? projetos.filter((p) => p.organizacao_id === organizacao.id) : projetos;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="titulo-pagina">Projetos</h1>
          <p className="text-sm text-suave">{organizacao?.nome}</p>
        </div>
        <div className="flex items-center gap-4">
          <label className="flex items-center gap-2 text-sm text-corpo">
            <input type="checkbox" checked={arquivados} onChange={(e) => setArquivados(e.target.checked)} className="accent-destaque" />
            Mostrar arquivados
          </label>
          <Botao onClick={() => setModal(true)} disabled={!organizacao}>+ Novo projeto</Botao>
        </div>
      </div>

      {erro && <Alerta>{erro}</Alerta>}
      {carregando ? <Carregando /> : visiveis.length === 0 ? (
        <Vazio>Nenhum projeto por aqui ainda. Crie o primeiro para começar o quadro da equipe.</Vazio>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {visiveis.map((p) => (
            <Link key={p.id} href={`/projetos/${p.id}`} className="cartao block p-5 transition hover:border-destaque">
              <div className="flex items-start justify-between gap-2">
                <h2 className="font-titulo text-lg font-semibold">{p.nome}</h2>
                {p.arquivado && <Selo>Arquivado</Selo>}
              </div>
              <p className="mt-2 line-clamp-2 min-h-[2.5rem] text-sm text-suave">{p.descricao || "Sem descrição."}</p>
              <p className="mt-4 text-xs text-fraco">
                {p.data_inicio || p.data_termino ? `${formatarData(p.data_inicio)} a ${formatarData(p.data_termino)}` : "Sem datas definidas"}
              </p>
            </Link>
          ))}
        </div>
      )}

      {organizacao && (
        <ModalNovoProjeto aberto={modal} aoFechar={() => setModal(false)} organizacaoId={organizacao.id}
          aoCriar={() => { setModal(false); avisar("Projeto criado com as colunas padrão.", "sucesso"); carregar(); }} />
      )}
    </div>
  );
}

function ModalNovoProjeto({ aberto, aoFechar, organizacaoId, aoCriar }: {
  aberto: boolean; aoFechar: () => void; organizacaoId: number; aoCriar: () => void;
}) {
  const [form, setForm] = useState({ nome: "", descricao: "", data_inicio: "", data_termino: "" });
  const [erro, setErro] = useState("");
  const [enviando, setEnviando] = useState(false);

  async function enviar(e: FormEvent) {
    e.preventDefault();
    setErro("");
    setEnviando(true);
    try {
      await projetoService.criar({
        nome: form.nome.trim(),
        descricao: form.descricao.trim() || null,
        data_inicio: form.data_inicio || null,
        data_termino: form.data_termino || null,
        organizacao_id: organizacaoId,
      });
      setForm({ nome: "", descricao: "", data_inicio: "", data_termino: "" });
      aoCriar();
    } catch (err) {
      setErro(mensagemDeErro(err));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <Modal aberto={aberto} aoFechar={aoFechar} titulo="Novo projeto">
      <form onSubmit={enviar} className="space-y-4">
        {erro && <Alerta>{erro}</Alerta>}
        <Campo rotulo="Nome" required maxLength={150} value={form.nome} onChange={(e) => setForm({ ...form, nome: e.target.value })} placeholder="Ex.: Cavernas – jogo de plataforma 2D" />
        <AreaTexto rotulo="Descrição" value={form.descricao} onChange={(e) => setForm({ ...form, descricao: e.target.value })} />
        <div className="grid grid-cols-2 gap-3">
          <Campo rotulo="Início" type="date" value={form.data_inicio} onChange={(e) => setForm({ ...form, data_inicio: e.target.value })} />
          <Campo rotulo="Término previsto" type="date" min={form.data_inicio || undefined} value={form.data_termino} onChange={(e) => setForm({ ...form, data_termino: e.target.value })} />
        </div>
        <p className="text-xs text-fraco">Você será o gerente do projeto e as colunas padrão (do Backlog à Concluída) serão criadas.</p>
        <div className="flex justify-end gap-2">
          <Botao type="button" variante="fantasma" onClick={aoFechar}>Cancelar</Botao>
          <Botao type="submit" carregando={enviando}>Criar projeto</Botao>
        </div>
      </form>
    </Modal>
  );
}
