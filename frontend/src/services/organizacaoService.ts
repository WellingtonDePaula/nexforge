import { http } from "@/lib/http";
import type { Organizacao, OrganizacaoAdmin, Usuario } from "@/types";

export const organizacaoService = {
  minhas: () => http<Organizacao[]>("/organizacoes"),

  criar: (nome: string) => http<OrganizacaoAdmin>("/organizacoes", { metodo: "POST", corpo: { nome } }),

  obterAdmin: (id: number) => http<OrganizacaoAdmin>(`/organizacoes/${id}`),

  regenerarCodigo: (id: number) =>
    http<OrganizacaoAdmin>(`/organizacoes/${id}/codigo-convite`, { metodo: "POST" }),

  listarUsuarios: (id: number) => http<Usuario[]>(`/organizacoes/${id}/usuarios`),

  vincularUsuario: (orgId: number, usuarioId: number) =>
    http<Usuario>(`/organizacoes/${orgId}/usuarios/${usuarioId}`, { metodo: "PUT" }),

  removerUsuario: (orgId: number, usuarioId: number) =>
    http(`/organizacoes/${orgId}/usuarios/${usuarioId}`, { metodo: "DELETE" }),

  atualizarUsuario: (usuarioId: number, dados: { nome?: string; observacao?: string | null; ativo?: boolean }) =>
    http<Usuario>(`/usuarios/${usuarioId}`, { metodo: "PATCH", corpo: dados }),
};
