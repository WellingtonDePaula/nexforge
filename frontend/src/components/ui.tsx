"use client";

import { Icone } from "@/components/Icone";
import { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode, SelectHTMLAttributes, TextareaHTMLAttributes, useEffect } from "react";

type Variante = "primario" | "secundario" | "perigo" | "fantasma";

const VARIANTES: Record<Variante, string> = {
  primario: "bg-destaque text-destaque-sobre hover:bg-destaque-escuro",
  secundario: "border border-borda bg-painel text-texto hover:border-destaque/60",
  perigo: "bg-red-600 text-white hover:bg-red-700",
  fantasma: "text-corpo hover:bg-tinta/5",
};

export function Botao({
  variante = "primario", carregando, className = "", children, disabled, ...resto
}: ButtonHTMLAttributes<HTMLButtonElement> & { variante?: Variante; carregando?: boolean }) {
  return (
    <button
      {...resto}
      disabled={disabled || carregando}
      className={`inline-flex items-center justify-center gap-2 rounded-md px-3.5 py-2 text-sm font-medium transition
        disabled:cursor-not-allowed disabled:opacity-50 ${VARIANTES[variante]} ${className}`}
    >
      {carregando && <Spinner pequeno />}
      {children}
    </button>
  );
}

export function Spinner({ pequeno }: { pequeno?: boolean }) {
  const tam = pequeno ? "h-4 w-4" : "h-6 w-6";
  return <span className={`inline-block ${tam} animate-spin rounded-full border-2 border-tinta/20 border-t-tinta`} />;
}

export function Carregando({ texto = "Carregando..." }: { texto?: string }) {
  return (
    <div className="flex items-center justify-center gap-3 py-16 text-suave">
      <Spinner /> {texto}
    </div>
  );
}

export function Campo({
  rotulo, erro, className = "", ...resto
}: InputHTMLAttributes<HTMLInputElement> & { rotulo: string; erro?: string }) {
  return (
    <label className="block">
      <span className="rotulo">{rotulo}</span>
      <input {...resto} className={`campo ${className}`} />
      {erro && <span className="mt-1 block text-xs text-red-400">{erro}</span>}
    </label>
  );
}

export function AreaTexto({ rotulo, ...resto }: TextareaHTMLAttributes<HTMLTextAreaElement> & { rotulo: string }) {
  return (
    <label className="block">
      <span className="rotulo">{rotulo}</span>
      <textarea {...resto} className="campo min-h-[90px]" />
    </label>
  );
}

export function Selecao({
  rotulo, children, ...resto
}: SelectHTMLAttributes<HTMLSelectElement> & { rotulo?: string }) {
  return (
    <label className="block">
      {rotulo && <span className="rotulo">{rotulo}</span>}
      <select {...resto} className="campo">
        {children}
      </select>
    </label>
  );
}

export function Selo({ children, classe = "bg-tinta/10 text-corpo ring-tinta/15" }: { children: ReactNode; classe?: string }) {
  return (
    <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-medium ring-1 ring-inset ${classe}`}>
      {children}
    </span>
  );
}

export function Alerta({ tipo = "erro", children }: { tipo?: "erro" | "info" | "sucesso"; children: ReactNode }) {
  const cores = {
    erro: "border-red-500/30 bg-red-500/10 text-red-300",
    info: "border-sky-500/30 bg-sky-500/10 text-sky-300",
    sucesso: "border-emerald-500/30 bg-emerald-500/10 text-emerald-300",
  };
  return <div className={`rounded-md border px-3 py-2 text-sm ${cores[tipo]}`}>{children}</div>;
}

export function Vazio({ children }: { children: ReactNode }) {
  return <div className="rounded-lg border border-dashed border-borda px-4 py-10 text-center text-sm text-suave">{children}</div>;
}

export function Modal({
  aberto, aoFechar, titulo, children, largo,
}: { aberto: boolean; aoFechar: () => void; titulo: string; children: ReactNode; largo?: boolean }) {
  useEffect(() => {
    if (!aberto) return;
    const aoTeclar = (e: KeyboardEvent) => e.key === "Escape" && aoFechar();
    document.addEventListener("keydown", aoTeclar);
    return () => document.removeEventListener("keydown", aoTeclar);
  }, [aberto, aoFechar]);

  if (!aberto) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-black/50 p-4"
      onMouseDown={(e) => e.target === e.currentTarget && aoFechar()}>
      <div role="dialog" aria-modal="true" aria-label={titulo}
        className={`cartao my-8 w-full ${largo ? "max-w-4xl" : "max-w-lg"}`}>
        <div className="flex items-center justify-between border-b border-borda px-5 py-3">
          <h2 className="text-base font-semibold">{titulo}</h2>
          <button onClick={aoFechar} aria-label="Fechar" className="rounded p-1 text-suave hover:bg-tinta/10 hover:text-texto"><Icone nome="fechar" /></button>
        </div>
        <div className="p-5">{children}</div>
      </div>
    </div>
  );
}

export function BarraProgresso({ valor }: { valor: number }) {
  return (
    <div className="h-2 w-full overflow-hidden rounded-full bg-tinta/10" role="progressbar" aria-valuenow={valor} aria-valuemin={0} aria-valuemax={100}>
      <div className="h-full rounded-full bg-destaque transition-all" style={{ width: `${valor}%` }} />
    </div>
  );
}
