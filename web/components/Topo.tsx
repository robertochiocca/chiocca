"use client";

// Cabeçalho de todas as telas (Fase E2): marca, navegação, idioma "PT | EN" lado a lado (aria-pressed) e tema, com
// ícone e rótulo acessível. Só o aviso fica fixo, numa linha compacta: no computador, o aviso e, na demonstração, a
// nota curta dela, na mesma linha (mudança 1 da proposta de UX, aprovada por Roberto em 30/11/2026: a faixa separada da
// demonstração saiu, e a nota completa fica na página inicial, junto da busca); no celular, a versão curta com "Saiba
// mais", que leva ao texto completo no rodapé. No celular, o menu é um diálogo de tela cheia: Buscar, Como funciona,
// Método, Como o motor foi testado, Estado do Chiocca, Ficha do motor, "Idioma: Português | English" e "Tema: Claro |
// Escuro", com o aviso no pé; fecha ao navegar, ao tocar fora dos itens, com Esc e com o botão de fechar.
// Origem do padrão de tema e do menu compacto: DireitoAberto (github.com/robertochiocca/DireitoAberto),
// web/components/Nav.tsx e web/app/layout.tsx, commit 102e3e2d9d70e87249d8df9215737e2d98b6358d, licença MIT.
import Link from "next/link";
import { usePathname, useSearchParams } from "next/navigation";
import { Suspense, useCallback, useEffect, useRef, useState } from "react";
import { AVISO } from "@/lib/contrato.mjs";
import { api, MODO_ESTATICO } from "@/lib/api";
import { useIdioma } from "@/lib/idioma";
import { REPOSITORIO } from "@/lib/textos";
import { useTema } from "@/lib/tema";

/** O ícone do tema, desenhado em linha na cor do texto (sem emoji): o sol leva ao tema claro; a lua, ao escuro. */
function IconeTema({ sol }: { sol: boolean }) {
  return (
    <svg className="icone-tema" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
      {sol ? (
        <>
          <circle cx="12" cy="12" r="4" />
          <path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
        </>
      ) : (
        <path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" />
      )}
    </svg>
  );
}

/** O ícone de fechar, em linha (sem caractere de símbolo). */
function IconeFechar() {
  return (
    <svg className="icone-tema" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
      <path d="M6 6l12 12M18 6L6 18" />
    </svg>
  );
}

export function linkFicha(idioma: "pt" | "en"): string {
  return `${REPOSITORIO}${idioma === "pt" ? "docs/ficha-do-motor.md" : "docs/en/engine-card.md"}`;
}

function Barra() {
  const { idioma, t, definir } = useIdioma();
  const [tema, definirTema] = useTema();
  const caminho = usePathname();
  const busca = useSearchParams();
  const [aberto, setAberto] = useState(false);
  const [demo, setDemo] = useState(false);
  const botaoMenu = useRef<HTMLButtonElement>(null);
  const botaoFechar = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!MODO_ESTATICO) api.saude().then((s) => setDemo(s.modo_demonstracao)).catch(() => setDemo(false));
  }, []);

  const fechar = useCallback((devolverFoco = false) => {
    setAberto(false);
    if (devolverFoco) botaoMenu.current?.focus();
  }, []);

  // Navegar (inclusive só trocando os parâmetros da página) fecha o menu.
  useEffect(() => setAberto(false), [caminho, busca]);

  // Com o menu aberto: foco no botão de fechar, Esc fecha e a página atrás não rola.
  useEffect(() => {
    if (!aberto) return;
    botaoFechar.current?.focus();
    const aoTeclar = (e: KeyboardEvent) => e.key === "Escape" && fechar(true);
    document.addEventListener("keydown", aoTeclar);
    document.documentElement.classList.add("menu-aberto");
    return () => {
      document.removeEventListener("keydown", aoTeclar);
      document.documentElement.classList.remove("menu-aberto");
    };
  }, [aberto, fechar]);

  // O rótulo do botão diz o tema para o qual ele leva: no claro, "Tema escuro"; no escuro, "Tema claro".
  const rotuloTema = tema === "dark" ? t.tema_claro : t.tema_escuro;
  const ficha = linkFicha(idioma);

  return (
    <>
      <header className="topo">
        <div className="wrap topo-in">
          <Link href="/" className="logo">
            <span className="ovo" aria-hidden="true" />
            Chiocca
          </Link>
          <nav className="nav-principal" aria-label={t.menu}>
            <Link href="/" aria-current={caminho === "/" ? "page" : undefined}>
              {t.nav_buscar}
            </Link>
            <Link href="/como-funciona" aria-current={caminho?.startsWith("/como-funciona") ? "page" : undefined}>
              {t.nav_como_funciona}
            </Link>
            <Link href="/metodo" aria-current={caminho?.startsWith("/metodo") ? "page" : undefined}>
              {t.nav_metodo}
            </Link>
            <Link href="/como-o-motor-foi-testado" aria-current={caminho?.startsWith("/como-o-motor") ? "page" : undefined}>
              {t.nav_testado}
            </Link>
            <Link href="/estado-do-chiocca" aria-current={caminho?.startsWith("/estado") ? "page" : undefined}>
              {t.nav_estado}
            </Link>
            <a href={ficha} rel="noopener noreferrer" target="_blank">
              {t.nav_ficha} ↗
            </a>
          </nav>
          <div className="controles">
            <div className="segmentado" role="group" aria-label={t.idioma_rotulo}>
              <button type="button" aria-pressed={idioma === "pt"} lang="pt" onClick={() => definir("pt")}>
                PT
              </button>
              <button type="button" aria-pressed={idioma === "en"} lang="en" onClick={() => definir("en")}>
                EN
              </button>
            </div>
            <button
              type="button"
              className="botao-icone"
              aria-label={rotuloTema}
              title={rotuloTema}
              onClick={() => definirTema(tema === "dark" ? "light" : "dark")}
            >
              <IconeTema sol={tema === "dark"} />
            </button>
          </div>
          <button
            ref={botaoMenu}
            type="button"
            className="menu-btn"
            aria-expanded={aberto}
            aria-controls="menu-celular"
            onClick={() => setAberto(true)}
          >
            {t.menu}
          </button>
        </div>
      </header>
      {aberto && (
        <div
          id="menu-celular"
          className="menu-celular"
          role="dialog"
          aria-modal="true"
          aria-label={t.menu}
          onClick={(e) => {
            // Tocar fora dos itens (no fundo do painel) fecha o menu.
            if (e.target === e.currentTarget) fechar();
          }}
        >
          <div className="menu-celular-topo" onClick={(e) => e.target === e.currentTarget && fechar()}>
            <span className="logo">
              <span className="ovo" aria-hidden="true" />
              Chiocca
            </span>
            <button ref={botaoFechar} type="button" className="botao-icone" aria-label={t.fechar_menu} onClick={() => fechar(true)}>
              <IconeFechar />
            </button>
          </div>
          <nav className="menu-celular-itens" aria-label={t.menu}>
            <Link href="/" onClick={() => fechar()}>
              {t.nav_buscar}
            </Link>
            <Link href="/como-funciona" onClick={() => fechar()}>
              {t.nav_como_funciona}
            </Link>
            <Link href="/metodo" onClick={() => fechar()}>
              {t.nav_metodo}
            </Link>
            <Link href="/como-o-motor-foi-testado" onClick={() => fechar()}>
              {t.nav_testado}
            </Link>
            <Link href="/estado-do-chiocca" onClick={() => fechar()}>
              {t.nav_estado}
            </Link>
            <a href={ficha} rel="noopener noreferrer" target="_blank" onClick={() => fechar()}>
              {t.nav_ficha} ↗
            </a>
          </nav>
          <div className="menu-celular-opcao">
            <span id="rotulo-idioma">{t.idioma_rotulo}</span>
            <div className="segmentado largo" role="group" aria-labelledby="rotulo-idioma">
              <button type="button" aria-pressed={idioma === "pt"} lang="pt" onClick={() => definir("pt")}>
                {t.idioma_pt}
              </button>
              <button type="button" aria-pressed={idioma === "en"} lang="en" onClick={() => definir("en")}>
                {t.idioma_en}
              </button>
            </div>
          </div>
          <div className="menu-celular-opcao">
            <span id="rotulo-tema">{t.tema_rotulo}</span>
            <div className="segmentado largo" role="group" aria-labelledby="rotulo-tema">
              <button type="button" aria-pressed={tema === "light"} onClick={() => definirTema("light")}>
                {t.tema_claro_curto}
              </button>
              <button type="button" aria-pressed={tema === "dark"} onClick={() => definirTema("dark")}>
                {t.tema_escuro_curto}
              </button>
            </div>
          </div>
          <p className="aviso-menu" role="note">
            {AVISO[idioma]}
          </p>
        </div>
      )}
      <div className="aviso" role="note">
        <div className="wrap">
          <span className="aviso-longo">
            <strong>{t.aviso_rotulo}:</strong> {AVISO[idioma]}
            {(MODO_ESTATICO || demo) && <span className="aviso-demo"> · {t.aviso_demo}</span>}
          </span>
          <span className="aviso-curto">
            <span className="aviso-curto-frase">{t.aviso_curto}</span> <a href="#aviso-completo">{t.saiba_mais}</a>
          </span>
        </div>
      </div>
    </>
  );
}

export default function Topo() {
  return (
    <Suspense>
      <Barra />
    </Suspense>
  );
}
