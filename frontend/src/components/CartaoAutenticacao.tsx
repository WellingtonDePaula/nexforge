import type { ReactNode } from "react";
import { Logo } from "@/components/Logo";

/*
  Tela de login/cadastro em duas colunas.

  IMAGEM (opcional): coloque uma arte em  public/imagens/login.jpg  (sugestão: vertical, ao menos 1200x1600,
  de preferência com tons escuros ou desfocada, porque o texto branco fica sobre ela; a sobreposição escura já garante a leitura). Se o arquivo não existir,
  o painel mostra apenas o fundo de cor da paleta, sem imagem quebrada.
*/
export function CartaoAutenticacao({ titulo, subtitulo, children }: { titulo: string; subtitulo: string; children: ReactNode }) {
  return (
    <main className="grid min-h-screen lg:grid-cols-[1.1fr_1fr]">
      <aside
        className="relative hidden flex-col justify-between bg-destaque-escuro bg-cover bg-center p-10 text-white lg:flex"
        style={{ backgroundImage: "linear-gradient(rgb(0 0 0 / 0.5), rgb(0 0 0 / 0.75)), url(/imagens/login.jpg)" }}
      >
        <div className="flex items-center gap-2.5">
          <Logo tamanho={32} />
          <span className="font-titulo text-xl font-semibold">GameBoard</span>
        </div>
        <div className="max-w-md">
          <p className="font-titulo text-3xl font-semibold leading-snug">Cada tarefa do jogo, num só quadro.</p>
          <p className="mt-3 text-sm text-white/85">
            Programação, arte, animação, level design e áudio organizados no mesmo lugar, do protótipo à entrega.
          </p>
        </div>
      </aside>

      <section className="flex items-center justify-center p-6">
        <div className="w-full max-w-sm">
          <div className="mb-8 flex items-center gap-2.5 lg:hidden">
            <Logo tamanho={28} />
            <span className="font-titulo text-lg font-semibold text-texto">GameBoard</span>
          </div>
          <h1 className="font-titulo text-3xl font-semibold tracking-tight text-texto">{titulo}</h1>
          <p className="mb-7 mt-1 text-sm text-suave">{subtitulo}</p>
          {children}
        </div>
      </section>
    </main>
  );
}
