/** @type {import('tailwindcss').Config} */

// As cores vêm de variáveis CSS (ver src/app/globals.css), o que permite trocar
// entre claro/escuro e entre paletas sem alterar nenhum componente.
const cor = (nome) => `rgb(var(--c-${nome}) / <alpha-value>)`;

module.exports = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        fundo: cor("fundo"),
        painel: cor("painel"),
        borda: cor("borda"),
        // Escala de texto: texto (títulos) > corpo > suave > fraco
        texto: cor("texto"),
        corpo: cor("corpo"),
        suave: cor("suave"),
        fraco: cor("fraco"),
        // "Tinta": mesma cor do texto, usada em fundos/bordas translúcidos (bg-tinta/5)
        tinta: cor("texto"),
        destaque: {
          DEFAULT: cor("destaque"),
          escuro: cor("destaque-escuro"),
          texto: cor("destaque-texto"),
          sobre: cor("destaque-sobre"),
        },
        // Tons de estado: só os tons de texto (200-400) mudam entre claro e escuro.
        red: { 200: cor("erro"), 300: cor("erro"), 400: cor("erro") },
        amber: { 200: cor("aviso"), 300: cor("aviso"), 400: cor("aviso") },
        emerald: { 200: cor("sucesso"), 300: cor("sucesso"), 400: cor("sucesso") },
        sky: { 200: cor("info"), 300: cor("info"), 400: cor("info") },
      },
      fontFamily: {
        sans: ["var(--fonte-inter)", "ui-sans-serif", "system-ui", '"Segoe UI"', "sans-serif"],
        titulo: ['"Iowan Old Style"', '"Palatino Linotype"', "Palatino", "Georgia", "serif"],
      },
    },
  },
  plugins: [],
};
