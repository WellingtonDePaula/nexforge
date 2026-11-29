import type { Metadata } from "next";
import type { ReactNode } from "react";
import { AuthProvider } from "@/contexts/AuthContext";
import { ToastProvider } from "@/contexts/ToastContext";
import "./globals.css";
import { Inter } from "next/font/google";

const inter = Inter({
  subsets: ["latin"],
  variable: "--fonte-inter",
  display: "swap",
});

export const metadata: Metadata = {
  title: "GameBoard",
  description: "Organização de tarefas para equipes de desenvolvimento de jogos Unity",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="pt-BR" className={inter.variable} suppressHydrationWarning>
      <head>
        {/* Aplica a paleta salva antes da primeira pintura, evitando o "piscar" de cores. */}
        <script dangerouslySetInnerHTML={{ __html: `try{var p=localStorage.getItem("gameboard:paleta");if(p)document.documentElement.dataset.paleta=p}catch(e){}` }} />
      </head>
      <body>
        <ToastProvider>
          <AuthProvider>{children}</AuthProvider>
        </ToastProvider>
      </body>
    </html>
  );
}
