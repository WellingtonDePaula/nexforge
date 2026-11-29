"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Logo } from "@/components/Logo";
import { SeletorPaleta } from "@/components/SeletorPaleta";
import { useAuth } from "@/contexts/AuthContext";

export function Navbar() {
  const { usuario, organizacao, escolherOrganizacao, sair } = useAuth();
  const caminho = usePathname();

  const link = (href: string, texto: string) => (
    <Link href={href}
      className={`rounded-md px-3 py-1.5 text-sm transition ${caminho.startsWith(href) ? "bg-tinta/10 text-texto" : "text-suave hover:text-texto"}`}>
      {texto}
    </Link>
  );

  return (
    <header className="sticky top-0 z-40 border-b border-borda bg-painel">
      <div className="mx-auto flex h-14 max-w-[1600px] items-center gap-4 px-4">
        <Link href="/projetos" className="flex items-center gap-2.5">
          <Logo />
          <span className="font-titulo text-lg font-semibold tracking-tight text-texto">GameBoard</span>
        </Link>
        <nav className="flex items-center gap-1">
          {link("/projetos", "Projetos")}
          {usuario?.superadmin && link("/admin", "Administração")}
        </nav>
        <div className="ml-auto flex items-center gap-3">
          <SeletorPaleta />
          {usuario && usuario.organizacoes.length > 1 ? (
            <select aria-label="Organização" value={organizacao?.id}
              onChange={(e) => escolherOrganizacao(Number(e.target.value))}
              className="rounded-md border border-borda bg-painel px-2 py-1 text-sm text-texto">
              {usuario.organizacoes.map((o) => <option key={o.id} value={o.id}>{o.nome}</option>)}
            </select>
          ) : (
            organizacao && <span className="hidden text-sm text-suave sm:inline">{organizacao.nome}</span>
          )}
          <span className="hidden text-sm text-corpo md:inline">
            {usuario?.nome}{usuario?.superadmin && <span className="ml-1 text-xs text-destaque-texto">(superadmin)</span>}
          </span>
          <button onClick={sair} className="rounded-md border border-borda px-3 py-1.5 text-sm text-corpo transition hover:border-destaque">Sair</button>
        </div>
      </div>
    </header>
  );
}
