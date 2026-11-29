"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";
import { Alerta, Botao, Campo } from "@/components/ui";
import { CartaoAutenticacao } from "@/components/CartaoAutenticacao";
import { useAuth } from "@/contexts/AuthContext";
import { mensagemDeErro } from "@/lib/http";
import { authService } from "@/services/authService";

export default function PaginaLogin() {
  const router = useRouter();
  const { usuario, carregando, definirUsuario } = useAuth();
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const [erro, setErro] = useState("");
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    if (!carregando && usuario) router.replace("/projetos");
  }, [carregando, usuario, router]);

  async function enviar(e: FormEvent) {
    e.preventDefault();
    setErro("");
    setEnviando(true);
    try {
      definirUsuario(await authService.login(email.trim(), senha));
      router.replace("/projetos");
    } catch (err) {
      setErro(mensagemDeErro(err));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <CartaoAutenticacao titulo="Entrar" subtitulo="Acesse o quadro da sua equipe.">
      <form onSubmit={enviar} className="space-y-4">
        {erro && <Alerta>{erro}</Alerta>}
        <Campo rotulo="Email" type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <Campo rotulo="Senha" type="password" required autoComplete="current-password" value={senha} onChange={(e) => setSenha(e.target.value)} />
        <Botao type="submit" carregando={enviando} className="w-full">Entrar</Botao>
      </form>
      <p className="mt-5 text-center text-sm text-suave">
        Ainda não tem conta?{" "}
        <Link href="/cadastro" className="text-destaque-texto hover:underline">Cadastre-se com um código de convite</Link>
      </p>
    </CartaoAutenticacao>
  );
}
