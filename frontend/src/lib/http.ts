// Cliente HTTP único do front. Todas as chamadas à API passam por aqui.
// - Mesma origem (/api/...), com cookies httpOnly do JWT.
// - CSRF: envia o cookie csrf_access_token no cabeçalho X-CSRF-TOKEN em POST/PATCH/PUT/DELETE.
// - Renova o token de acesso (uma vez) quando a API responde 401.

export class ErroApi extends Error {
  status: number;
  constructor(status: number, mensagem: string) {
    super(mensagem);
    this.status = status;
  }
}

type Metodo = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
type Query = Record<string, string | number | boolean | undefined | null>;

interface Opcoes {
  metodo?: Metodo;
  corpo?: unknown;
  query?: Query;
}

const BASE = "/api";

function lerCookie(nome: string): string {
  if (typeof document === "undefined") return "";
  const par = document.cookie.split("; ").find((c) => c.startsWith(`${nome}=`));
  return par ? decodeURIComponent(par.split("=")[1]) : "";
}

function montarUrl(caminho: string, query?: Query): string {
  const params = new URLSearchParams();
  Object.entries(query ?? {}).forEach(([chave, valor]) => {
    // Ignora vazios e "false" (a API trata ausência como falso).
    if (valor === undefined || valor === null || valor === "" || valor === false) return;
    params.set(chave, String(valor));
  });
  const texto = params.toString();
  return `${BASE}${caminho}${texto ? `?${texto}` : ""}`;
}

async function extrairMensagem(resposta: Response): Promise<string> {
  try {
    const dados = await resposta.json();
    if (dados?.errors) {
      // Erros de validação do flask-smorest: { errors: { json: { campo: ["msg"] } } }
      const partes: string[] = [];
      Object.values(dados.errors).forEach((grupo) =>
        Object.entries(grupo as Record<string, unknown>).forEach(([campo, msgs]) => {
          const texto = Array.isArray(msgs) ? msgs.join(" ") : String(msgs);
          partes.push(`${campo}: ${texto}`);
        }),
      );
      if (partes.length) return partes.join(" | ");
    }
    if (dados?.message) return String(dados.message);
  } catch {
    /* corpo não é JSON */
  }
  return `Erro ${resposta.status}`;
}

let renovacao: Promise<boolean> | null = null;

function renovarSessao(): Promise<boolean> {
  if (!renovacao) {
    renovacao = fetch(`${BASE}/auth/refresh`, {
      method: "POST",
      credentials: "same-origin",
      headers: { "X-CSRF-TOKEN": lerCookie("csrf_refresh_token") },
    })
      .then((r) => r.ok)
      .catch(() => false)
      .finally(() => {
        renovacao = null;
      });
  }
  return renovacao;
}

async function executar(caminho: string, opcoes: Opcoes): Promise<Response> {
  const metodo = opcoes.metodo ?? "GET";
  const headers: Record<string, string> = {};
  if (opcoes.corpo !== undefined) headers["Content-Type"] = "application/json";
  if (metodo !== "GET") headers["X-CSRF-TOKEN"] = lerCookie("csrf_access_token");
  return fetch(montarUrl(caminho, opcoes.query), {
    method: metodo,
    headers,
    credentials: "same-origin",
    body: opcoes.corpo !== undefined ? JSON.stringify(opcoes.corpo) : undefined,
  });
}

async function comRenovacao(caminho: string, opcoes: Opcoes): Promise<Response> {
  let resposta = await executar(caminho, opcoes);
  const ehAuth = caminho.startsWith("/auth/");
  if (resposta.status === 401 && !ehAuth) {
    if (await renovarSessao()) {
      resposta = await executar(caminho, opcoes);
    }
    if (resposta.status === 401 && typeof window !== "undefined") {
      window.dispatchEvent(new Event("sessao-expirada"));
    }
  }
  return resposta;
}

export async function http<T = void>(caminho: string, opcoes: Opcoes = {}): Promise<T> {
  const resposta = await comRenovacao(caminho, opcoes);
  if (!resposta.ok) throw new ErroApi(resposta.status, await extrairMensagem(resposta));
  if (resposta.status === 204) return undefined as T;
  return (await resposta.json()) as T;
}

/** Baixa um arquivo (ex.: exportação CSV/JSON) respeitando erros da API. */
export async function baixarArquivo(caminho: string, query: Query, nomeArquivo: string): Promise<void> {
  const resposta = await comRenovacao(caminho, { query });
  if (!resposta.ok) throw new ErroApi(resposta.status, await extrairMensagem(resposta));
  const blob = await resposta.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = nomeArquivo;
  a.click();
  URL.revokeObjectURL(url);
}

export function mensagemDeErro(erro: unknown): string {
  return erro instanceof Error ? erro.message : "Ocorreu um erro inesperado.";
}
