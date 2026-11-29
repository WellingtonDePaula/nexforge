import { http } from "@/lib/http";
import type { Usuario } from "@/types";

export const authService = {
  login: (email: string, senha: string) =>
    http<Usuario>("/auth/login", { metodo: "POST", corpo: { email, senha } }),

  cadastrar: (dados: { nome: string; email: string; senha: string; codigo_convite: string }) =>
    http<Usuario>("/auth/cadastro", { metodo: "POST", corpo: dados }),

  logout: () => http("/auth/logout", { metodo: "POST" }),

  eu: () => http<Usuario>("/auth/eu"),
};
