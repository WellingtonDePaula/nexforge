// Datas "YYYY-MM-DD" são tratadas como datas locais (sem fuso) para não "voltar um dia".
export function formatarData(valor: string | null | undefined): string {
  if (!valor) return "—";
  const [ano, mes, dia] = valor.slice(0, 10).split("-");
  return `${dia}/${mes}/${ano}`;
}

export function formatarDataHora(valor: string | null | undefined): string {
  if (!valor) return "—";
  // A API devolve datetimes em UTC sem sufixo de fuso.
  const iso = /[zZ]|[+-]\d{2}:?\d{2}$/.test(valor) ? valor : `${valor}Z`;
  return new Date(iso).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
}

export function hojeISO(): string {
  const d = new Date();
  const mes = String(d.getMonth() + 1).padStart(2, "0");
  const dia = String(d.getDate()).padStart(2, "0");
  return `${d.getFullYear()}-${mes}-${dia}`;
}

export function estaAtrasada(dataLimite: string | null, concluida: boolean): boolean {
  return !!dataLimite && !concluida && dataLimite < hojeISO();
}

export function porcentagem(parte: number, total: number): number {
  return total === 0 ? 0 : Math.round((parte / total) * 100);
}
