import { baixarArquivo, http } from "@/lib/http";

export interface ResultadoArquivamento {
  [chave: string]: unknown;
}

export const adminService = {
  arquivarAno: (ano: number, organizacaoId?: number) =>
    http<ResultadoArquivamento>("/admin/arquivamento", {
      metodo: "POST",
      corpo: { ano, ...(organizacaoId ? { organizacao_id: organizacaoId } : {}) },
    }),

  exportar: (ano: number, formato: "csv" | "json", organizacaoId?: number) =>
    baixarArquivo("/admin/exportacao", { ano, formato, organizacao_id: organizacaoId }, `tarefas-${ano}.${formato}`),
};
