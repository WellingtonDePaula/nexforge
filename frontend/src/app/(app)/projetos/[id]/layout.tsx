"use client";

import Link from "next/link";
import { useParams, usePathname } from "next/navigation";
import { ReactNode } from "react";
import { Icone } from "@/components/Icone";
import { Selo } from "@/components/ui";
import { ProjetoProvider, useProjeto } from "@/contexts/ProjetoContext";
import { PAPEIS, rotuloDe } from "@/lib/constantes";

export default function LayoutProjeto({ children }: { children: ReactNode }) {
  const { id } = useParams<{ id: string }>();
  return (
    <ProjetoProvider projetoId={Number(id)}>
      <Cabecalho id={id}>{children}</Cabecalho>
    </ProjetoProvider>
  );
}

function Cabecalho({ id, children }: { id: string; children: ReactNode }) {
  const { projeto, papel } = useProjeto();
  const caminho = usePathname();
  const base = `/projetos/${id}`;
  const abas = [
    { href: base, texto: "Quadro" },
    { href: `${base}/sprints`, texto: "Sprints" },
    { href: `${base}/resumo`, texto: "Resumo" },
    { href: `${base}/configuracoes`, texto: "Configurações" },
  ];

  return (
    <div className="space-y-5">
      <div>
        <Link href="/projetos" className="inline-flex items-center gap-1 text-xs text-suave hover:text-texto"><Icone nome="voltar" tamanho={14} />Projetos</Link>
        <div className="mt-1 flex flex-wrap items-center gap-3">
          <h1 className="titulo-pagina">{projeto.nome}</h1>
          <Selo classe="bg-destaque/15 text-destaque-texto ring-destaque/30">{rotuloDe(PAPEIS, papel)}</Selo>
          {projeto.arquivado && <Selo>Arquivado · somente leitura</Selo>}
        </div>
      </div>
      <nav className="flex gap-1 border-b border-borda">
        {abas.map((a) => {
          const ativa = a.href === base ? caminho === base : caminho.startsWith(a.href);
          return (
            <Link key={a.href} href={a.href}
              className={`-mb-px border-b-2 px-4 py-2 text-sm transition ${ativa ? "border-destaque text-texto" : "border-transparent text-suave hover:text-texto"}`}>
              {a.texto}
            </Link>
          );
        })}
      </nav>
      {children}
    </div>
  );
}
