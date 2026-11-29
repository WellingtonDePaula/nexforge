"use client";

import { useEffect, useState } from "react";

const PALETAS = [
  { id: "neutro", rotulo: "Neutro", amostra: "#1f6f78" },
  { id: "terroso", rotulo: "Terroso", amostra: "#b25434" },
] as const;

type IdPaleta = (typeof PALETAS)[number]["id"];
export const CHAVE_PALETA = "gameboard:paleta";

/** Alterna entre as paletas. A escolha fica no navegador e é aplicada em <html data-paleta>. */
export function SeletorPaleta() {
  const [paleta, setPaleta] = useState<IdPaleta>("neutro");

  useEffect(() => {
    setPaleta(document.documentElement.dataset.paleta === "terroso" ? "terroso" : "neutro");
  }, []);

  function escolher(id: IdPaleta) {
    setPaleta(id);
    document.documentElement.dataset.paleta = id;
    try { localStorage.setItem(CHAVE_PALETA, id); } catch { /* ignora */ }
  }

  return (
    <div role="group" aria-label="Paleta de cores" className="flex items-center gap-1 rounded-md border border-borda p-0.5">
      {PALETAS.map((p) => (
        <button key={p.id} onClick={() => escolher(p.id)} aria-pressed={paleta === p.id} title={`Paleta ${p.rotulo}`}
          className={`flex items-center gap-1.5 rounded px-2 py-1 text-xs transition
            ${paleta === p.id ? "bg-tinta/10 text-texto" : "text-suave hover:text-texto"}`}>
          <span className="h-2.5 w-2.5 rounded-full" style={{ background: p.amostra }} />
          <span className="hidden sm:inline">{p.rotulo}</span>
        </button>
      ))}
    </div>
  );
}
