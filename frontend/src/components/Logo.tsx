/*
  LOGO: espaço reservado.
  Por enquanto é uma marca simples (três colunas de um quadro kanban).
  Para usar a sua imagem, coloque o arquivo em public/ (ex.: public/logo.png) e troque o <svg> por:
    <img src="/logo.png" alt="GameBoard" width={tamanho} height={tamanho} className="rounded" />
*/
export function Logo({ tamanho = 28 }: { tamanho?: number }) {
  return (
    <svg width={tamanho} height={tamanho} viewBox="0 0 32 32" role="img" aria-label="GameBoard">
      <rect width="32" height="32" rx="7" className="fill-destaque" />
      <rect x="6" y="7" width="5" height="18" rx="1.5" className="fill-destaque-sobre" opacity="0.95" />
      <rect x="13.5" y="7" width="5" height="12" rx="1.5" className="fill-destaque-sobre" opacity="0.75" />
      <rect x="21" y="7" width="5" height="15" rx="1.5" className="fill-destaque-sobre" opacity="0.55" />
    </svg>
  );
}
