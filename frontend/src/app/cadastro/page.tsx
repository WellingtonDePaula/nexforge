"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { Alerta, Botao, Campo } from "@/components/ui";
import { CartaoAutenticacao } from "@/components/CartaoAutenticacao";
import { useAuth } from "@/contexts/AuthContext";
import { mensagemDeErro } from "@/lib/http";
import { authService } from "@/services/authService";

export default function PaginaCadastro() {
  const router = useRouter();
  const { definirUsuario } = useAuth();
  const [form, setForm] = useState({ nome: "", email: "", senha: "", codigo_convite: "" });
  const [erro, setErro] = useState("");
  const [enviando, setEnviando] = useState(false);

  const mudar = (campo: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm((f) => ({ ...f, [campo]: e.target.value }));

  async function enviar(e: FormEvent) {
    e.preventDefault();
    setErro("");
    setEnviando(true);
    try {
      // O cadastro não abre sessão: após criar a conta, faz o login em seguida.
      await authService.cadastrar({ ...form, nome: form.nome.trim(), email: form.email.trim(), codigo_convite: form.codigo_convite.trim() });
      definirUsuario(await authService.login(form.email.trim(), form.senha));
      router.replace("/projetos");
    } catch (err) {
      setErro(mensagemDeErro(err));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <CartaoAutenticacao titulo="Criar conta" subtitulo="Use o código de convite da sua organização.">
      <form onSubmit={enviar} className="space-y-4">
        {erro && <Alerta>{erro}</Alerta>}
        <Campo rotulo="Nome" required minLength={2} maxLength={120} value={form.nome} onChange={mudar("nome")} />
        <Campo rotulo="Email" type="email" required autoComplete="email" value={form.email} onChange={mudar("email")} />
        <Campo rotulo="Senha (mín. 8 caracteres)" type="password" required minLength={8} maxLength={128} autoComplete="new-password" value={form.senha} onChange={mudar("senha")} />
        <Campo rotulo="Código de convite" required maxLength={32} placeholder="Ex.: FABTEC26" value={form.codigo_convite} onChange={mudar("codigo_convite")} />
        <Botao type="submit" carregando={enviando} className="w-full">Criar conta</Botao>
      </form>
      <p className="mt-5 text-center text-sm text-suave">
        Já tem conta? <Link href="/login" className="text-destaque-texto hover:underline">Entrar</Link>
      </p>
    </CartaoAutenticacao>
  );
}
