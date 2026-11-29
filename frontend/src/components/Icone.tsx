// Ícones de traço simples (estilo "linha"), no lugar de emojis. Herdam a cor do texto (currentColor).
// Para adicionar um ícone, inclua o desenho (SVG 24x24) no mapa abaixo.
const DESENHOS = {
  fechar: <path d="M18 6 6 18M6 6l12 12" />,
  mais: <path d="M12 5v14M5 12h14" />,
  cadeado: <><rect x="4" y="11" width="16" height="10" rx="2" /><path d="M8 11V7a4 4 0 0 1 8 0v4" /></>,
  calendario: <><rect x="3" y="5" width="18" height="16" rx="2" /><path d="M16 3v4M8 3v4M3 10h18" /></>,
  alerta: <><path d="M10.3 4 2.8 17a2 2 0 0 0 1.7 3h15a2 2 0 0 0 1.7-3L13.7 4a2 2 0 0 0-3.4 0Z" /><path d="M12 9.5v4M12 17h.01" /></>,
  check: <path d="m20 6-11 11-5-5" />,
  circulo: <circle cx="12" cy="12" r="8" />,
  editar: <><path d="M12 20h9" /><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z" /></>,
  arquivo: <><rect x="3" y="4" width="18" height="4" rx="1" /><path d="M5 8v10a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8M10 12h4" /></>,
  play: <path d="M7 4v16l13-8Z" />,
  stop: <rect x="6" y="6" width="12" height="12" rx="1.5" />,
  baixar: <><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3" /></>,
  subtarefa: <path d="M5 4v7a3 3 0 0 0 3 3h11M15 10l4 4-4 4" />,
  voltar: <path d="m15 18-6-6 6-6" />,
  seta: <path d="M5 12h14M13 6l6 6-6 6" />,
} as const;

export type NomeIcone = keyof typeof DESENHOS;

export function Icone({ nome, tamanho = 16, className = "" }: { nome: NomeIcone; tamanho?: number; className?: string }) {
  return (
    <svg width={tamanho} height={tamanho} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.75}
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" className={`shrink-0 ${className}`}>
      {DESENHOS[nome]}
    </svg>
  );
}
