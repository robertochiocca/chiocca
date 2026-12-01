// Estrutura de todas as telas: barra fixa com navegação e aviso, conteúdo e rodapé.
// Origem do script de tema antes da hidratação: DireitoAberto (github.com/robertochiocca/DireitoAberto),
// web/app/layout.tsx, commit 102e3e2d9d70e87249d8df9215737e2d98b6358d, licença MIT. Adaptado: sem fontes externas.
import type { Metadata, Viewport } from "next";
import "./globals.css";
import Rodape from "@/components/Rodape";
import FaixaPrevia from "@/components/FaixaPrevia";
import Topo from "@/components/Topo";
import { ProvedorIdioma } from "@/lib/idioma";

// A prévia da proposta de UX (NEXT_PUBLIC_PREVIA=1): fora dos buscadores e com a faixa fixa "prévia, não é o site
// oficial" (decisão de Roberto de 30/11/2026). O site oficial não muda e não linka a prévia.
const PREVIA = process.env.NEXT_PUBLIC_PREVIA === "1";

export const metadata: Metadata = {
  title: "Chiocca — alerta, não acusação",
  description:
    "Sinais estatísticos sobre demonstrações financeiras públicas de companhias abertas brasileiras, como eram em cada data. Não é acusação, não é recomendação de investimento.",
  ...(PREVIA ? { robots: { index: false, follow: false } } : {}),
};

export const viewport: Viewport = { width: "device-width", initialScale: 1 };

const temaInicial = `
(function(){
  try{
    var t = localStorage.getItem("chiocca-tema") ||
      (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    document.documentElement.setAttribute("data-theme", t);
  }catch(e){}
})();`;

// Na demonstração estática não há servidor para mandar os cabeçalhos de segurança (next.config.mjs): a mesma
// política de conteúdo vai numa <meta>. frame-ancestors não vale em <meta> e fica a cargo da hospedagem.
const ESTATICO = process.env.NEXT_PUBLIC_MODO_ESTATICO === "1";
const CSP_ESTATICO = [
  "default-src 'self'",
  "script-src 'self' 'unsafe-inline'",
  "style-src 'self' 'unsafe-inline'",
  "font-src 'self'",
  "img-src 'self' data:",
  "connect-src 'self'",
  "frame-src 'self'",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
].join("; ");

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-BR" suppressHydrationWarning>
      <head>
        {ESTATICO && <meta httpEquiv="Content-Security-Policy" content={CSP_ESTATICO} />}
        {ESTATICO && <meta name="referrer" content="strict-origin-when-cross-origin" />}
        <script dangerouslySetInnerHTML={{ __html: temaInicial }} />
      </head>
      <body>
        <ProvedorIdioma>
          <Topo />
          <main id="conteudo" className="wrap">
            {children}
          </main>
          <Rodape />
          {PREVIA && <FaixaPrevia />}
        </ProvedorIdioma>
      </body>
    </html>
  );
}
