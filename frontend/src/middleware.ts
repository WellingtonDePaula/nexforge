import { NextRequest, NextResponse } from "next/server";

// Barreira simples: sem cookie de sessão, vai para o login. A validação real do JWT é da API;
// se o cookie estiver vencido/inválido, o AuthProvider redireciona ao detectar 401.
export function middleware(req: NextRequest) {
  const temSessao = req.cookies.has("access_token_cookie") || req.cookies.has("refresh_token_cookie");
  if (!temSessao) {
    const url = req.nextUrl.clone();
    url.pathname = "/login";
    url.search = "";
    return NextResponse.redirect(url);
  }
  return NextResponse.next();
}

export const config = { matcher: ["/projetos/:path*", "/admin/:path*"] };
