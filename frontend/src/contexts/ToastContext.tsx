"use client";

import { createContext, ReactNode, useCallback, useContext, useState } from "react";

type Tipo = "erro" | "sucesso" | "info";
interface Toast { id: number; tipo: Tipo; texto: string }

const Contexto = createContext<{ avisar: (texto: string, tipo?: Tipo) => void } | null>(null);

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);

  const avisar = useCallback((texto: string, tipo: Tipo = "info") => {
    const id = Date.now() + Math.random();
    setToasts((t) => [...t, { id, tipo, texto }]);
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), 5000);
  }, []);

  const cores: Record<Tipo, string> = {
    erro: "border-l-red-500",
    sucesso: "border-l-emerald-500",
    info: "border-l-destaque",
  };

  return (
    <Contexto.Provider value={{ avisar }}>
      {children}
      <div className="pointer-events-none fixed bottom-4 right-4 z-[60] flex w-80 flex-col gap-2" aria-live="polite">
        {toasts.map((t) => (
          <div key={t.id} className={`pointer-events-auto rounded-md border border-borda border-l-4 bg-painel px-3 py-2 text-sm text-texto shadow-md ${cores[t.tipo]}`}>
            {t.texto}
          </div>
        ))}
      </div>
    </Contexto.Provider>
  );
}

export function useToast() {
  const ctx = useContext(Contexto);
  if (!ctx) throw new Error("useToast fora do ToastProvider");
  return ctx;
}
