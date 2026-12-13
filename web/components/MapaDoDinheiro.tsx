"use client";

// O mapa do dinheiro (mudança 5 da proposta de UX), aprovado por Roberto para o site oficial em 09/12/2026: de onde
// veio e para onde foi o caixa do ano, como a companhia declarou na DFC. As regras estão em
// docs/mapa-do-dinheiro-regras.md; os números vêm do JSON gerado por chiocca/v2/mapa_do_dinheiro.py (o comando `site`,
// com o manifesto de SHA-256), sem conta feita aqui além de largura e fração. O nome é o
// da época, do FCA (campo nome_da_epoca); nunca o nome atual do cadastro. Descritivo, não é alerta nem acusação.
import { useEffect, useId, useState } from "react";
import GraficoOuTabela from "@/components/GraficoOuTabela";
import { data as fdata, inteiro, milhoes, pct } from "@/lib/formato";
import { fmt, type Textos } from "@/lib/textos";
import type { Idioma } from "@/lib/tipos";

const PREFIXO = process.env.NEXT_PUBLIC_BASE_PATH ?? "";

type Faixa = { classe: string; lado: "fonte" | "uso"; valor: number };
type Linha = {
  classe: string;
  lado: string;
  cd_conta: string | null;
  ds_conta: string | null;
  valor: number;
  classe_pelo_texto?: string; // a linha com o sinal oposto ao da classe que o texto indicava (seção 3 das regras)
};
type Conferencia = { variacao_dfc: number; variacao_balanco: number | null; diferenca: number | null; fecha: boolean | null };
export type MapaAno = {
  exercicio: number;
  nome_da_epoca: string | null;
  metodo: string;
  tipo: string;
  caixa_do_ano: number;
  linhas_repetidas_contadas_uma_vez: number;
  faixas: Faixa[];
  linhas: Linha[];
  por_classe: Record<string, number>;
  destaques: {
    gerado_nas_operacoes: number;
    captado_de_terceiros: number;
    devolvido_aos_acionistas: number;
    variacao_do_caixa: Conferencia;
  };
  minibarras: Record<string, (number | null)[]>;
  minibarras_exercicios: number[];
  fonte: { documento: string; versao: number; entregue_em: string; primeira_entrega: string; arquivo: string; sha256: string | null };
};
export type MapasDaCompanhia = {
  cd_cvm: string;
  exercicios: Record<string, MapaAno>;
  exercicios_entregues_depois_da_data_maxima: number[];
  exercicios_sem_mapa_conta_repetida_com_conteudo_diferente: number[];
};

const PELO_LADO = new Set(["variacao_caixa", "operacoes", "outros_investimento", "outros_financiamento"]);

/** O rótulo de uma faixa: a variação do caixa, as operações e os "outros" mudam de nome com o lado (os "outros" são
 * "outras entradas" do lado das fontes e "outras saídas" do lado dos usos). */
export function rotulo(f: { classe: string; lado: string }, t: Textos): string {
  const c = t.mapa_classes as Record<string, string>;
  if (PELO_LADO.has(f.classe)) return c[`${f.classe}_${f.lado}`];
  return c[f.classe] ?? f.classe;
}

/** O rótulo de uma linha na tabela: o da faixa e, se o sinal é oposto ao da classe do texto, a classe que o texto
 * indicava. */
export function rotuloLinha(l: Linha, t: Textos): string {
  const c = t.mapa_classes as Record<string, string>;
  if (!l.classe_pelo_texto) return rotulo(l, t);
  return `${rotulo(l, t)} (${fmt(t.mapa_sinal_oposto, { c: c[l.classe_pelo_texto] ?? l.classe_pelo_texto })})`;
}

function Minibarra({ x, y, valores }: { x: number; y: number; valores: (number | null)[] }) {
  const max = Math.max(...valores.map((v) => Math.abs(v ?? 0)), 1);
  return (
    <g aria-hidden="true">
      {valores.map((v, i) => {
        const h = v === null ? 0 : Math.max(1, (Math.abs(v) / max) * 14);
        return v === null ? (
          <line key={i} x1={x + i * 8} x2={x + i * 8 + 6} y1={y} y2={y} stroke="var(--line)" />
        ) : (
          <rect key={i} x={x + i * 8} y={y - h} width={6} height={h} fill={v < 0 ? "none" : "var(--ink-2)"} stroke="var(--ink-2)" />
        );
      })}
    </g>
  );
}

function Desenho({ m, t, idioma }: { m: MapaAno; t: Textos; idioma: Idioma }) {
  const hachura = useId().replace(/:/g, "");
  const fontes = m.faixas.filter((f) => f.lado === "fonte");
  const usos = m.faixas.filter((f) => f.lado === "uso");
  const n = Math.max(fontes.length, usos.length, 1);
  const B = Math.max(240, 34 * n);
  const H = B + 20;
  const total = m.caixa_do_ano || 1;
  const coluna = (fs: Faixa[]) => {
    let y = 10;
    return fs.map((f, i) => {
      const h = (f.valor / total) * B;
      const r = { f, y, h, ly: 10 + ((i + 0.5) * B) / fs.length };
      y += h;
      return r;
    });
  };
  const esq = coluna(fontes);
  const dir = coluna(usos);
  // 60 unidades de margem à esquerda (viewBox começa em -60), para os rótulos longos das fontes não serem cortados
  return (
    <svg viewBox={`-60 0 760 ${H}`} width="100%" role="img" aria-label={t.mapa_legenda_desenho} className="mapa-desenho">
      <defs>
        <pattern id={hachura} width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width="6" height="6" fill="var(--card)" />
          <line x1="0" y1="0" x2="0" y2="6" stroke="var(--ink-2)" strokeWidth="2" />
        </pattern>
      </defs>
      {esq.map(({ f, y, h }) => (
        <path key={`fl-${f.classe}`} d={`M220 ${y} L310 ${y} L310 ${y + h} L220 ${y + h} Z`} fill="var(--line)" opacity="0.6" />
      ))}
      {dir.map(({ f, y, h }) => (
        <path key={`fr-${f.classe}`} d={`M340 ${y} L430 ${y} L430 ${y + h} L340 ${y + h} Z`} fill="var(--line)" opacity="0.6" />
      ))}
      <rect x={310} y={10} width={30} height={B} fill="var(--ink)" />
      <text x={325} y={H - 1} textAnchor="middle" fontSize="11" fill="var(--ink-2)">
        {t.mapa_caixa_do_ano}
      </text>
      {esq.map(({ f, y, h, ly }) => (
        <g key={`l-${f.classe}`}>
          <rect x={200} y={y} width={20} height={Math.max(h, 1)} fill="var(--ink-2)" stroke="var(--card)" />
          <line x1={196} y1={ly} x2={200} y2={y + h / 2} stroke="var(--ink-2)" />
          <text x={148} y={ly - 2} textAnchor="end" fontSize="12" fill="var(--ink)">
            {rotulo(f, t)}
          </text>
          <text x={148} y={ly + 12} textAnchor="end" fontSize="11" fill="var(--ink-2)">
            R$ {milhoes(f.valor, idioma)} mi · {pct(f.valor / total, idioma)}
          </text>
          <Minibarra x={154} y={ly + 8} valores={m.minibarras[f.classe] ?? []} />
        </g>
      ))}
      {dir.map(({ f, y, h, ly }) => (
        <g key={`r-${f.classe}`}>
          <rect x={430} y={y} width={20} height={Math.max(h, 1)} fill={`url(#${hachura})`} stroke="var(--ink-2)" />
          <line x1={450} y1={y + h / 2} x2={454} y2={ly} stroke="var(--ink-2)" />
          <Minibarra x={458} y={ly + 8} valores={m.minibarras[f.classe] ?? []} />
          <text x={502} y={ly - 2} fontSize="12" fill="var(--ink)">
            {rotulo(f, t)}
          </text>
          <text x={502} y={ly + 12} fontSize="11" fill="var(--ink-2)">
            R$ {milhoes(f.valor, idioma)} mi · {pct(f.valor / total, idioma)}
          </text>
        </g>
      ))}
    </svg>
  );
}

export function MapaDoAno({ m, versaoUsada, t, idioma }: { m: MapaAno; versaoUsada: number | null; t: Textos; idioma: Idioma }) {
  const d = m.destaques;
  const c = d.variacao_do_caixa;
  const total = m.caixa_do_ano || 1;
  const anos = m.minibarras_exercicios;
  const ultimos = (classe: string) =>
    (m.minibarras[classe] ?? []).map((v, i) => `${anos[i]}: ${v === null ? t.mapa_sem_dado : milhoes(v, idioma)}`).join("; ");
  // a faixa fica fixa logo abaixo do aviso fixo do site, que muda de altura entre o celular e o computador
  const [topoFaixa, setTopoFaixa] = useState(0);
  useEffect(() => {
    const aviso = document.querySelector(".aviso");
    if (!aviso) return;
    const mede = () => setTopoFaixa(aviso.getBoundingClientRect().height);
    mede();
    const obs = new ResizeObserver(mede);
    obs.observe(aviso);
    return () => obs.disconnect();
  }, []);
  return (
    <div className="mapa">
      <p className="mapa-faixa" role="note" style={{ top: topoFaixa }}>
        {t.mapa_faixa}
      </p>
      <p>
        <span className="rotulo">{t.mapa_nome}:</span> {m.nome_da_epoca ?? t.mapa_sem_nome} · DFP {m.exercicio} ·{" "}
        {t.tipos[m.tipo] ?? m.tipo} · {t.mapa_metodos[m.metodo as "DFC_MI" | "DFC_MD"] ?? m.metodo}
      </p>
      {versaoUsada !== null && versaoUsada !== m.fonte.versao && (
        <p className="discreto">{fmt(t.mapa_versao_posterior, { v: m.fonte.versao, d: fdata(m.fonte.entregue_em, idioma), u: versaoUsada })}</p>
      )}
      <div className="grade mapa-destaques">
        {(
          [
            [t.mapa_gerado, d.gerado_nas_operacoes],
            [t.mapa_captado, d.captado_de_terceiros],
            [t.mapa_devolvido, d.devolvido_aos_acionistas],
            [t.mapa_variacao, c.variacao_dfc],
          ] as [string, number][]
        ).map(([r, v], i) => (
          <div key={r} className="cartao">
            <p className="rotulo">{r}</p>
            <p className="mapa-numero">R$ {milhoes(v, idioma)} mi</p>
            {/* a conferência com o balanço fica junto dos números em destaque, no cartão da variação do caixa;
                a diferença vai em reais e o texto não sugere causa (seção 4 das regras) */}
            {i === 3 && (
              <p className="mapa-conferencia">
                {c.fecha === null ? t.mapa_sem_balanco : c.fecha ? t.mapa_confere : fmt(t.mapa_nao_fecha, { x: inteiro(c.diferenca, idioma) })}
              </p>
            )}
          </div>
        ))}
      </div>
      <GraficoOuTabela
        legenda={t.mapa_legenda_tabela}
        cabecalhos={[t.tab_linha_mapa, t.tab_lado, t.tab_valor_mi, t.tab_fracao, fmt(t.tab_ultimos, { n: anos.length })]}
        linhas={m.faixas.map((f) => [
          rotulo(f, t),
          f.lado === "fonte" ? t.mapa_fontes : t.mapa_usos,
          milhoes(f.valor, idioma),
          pct(f.valor / total, idioma),
          ultimos(f.classe),
        ])}
        t={t}
      >
        <div className="mapa-cabecalho" aria-hidden="true">
          <span>{t.mapa_fontes}</span>
          <span>{t.mapa_usos}</span>
        </div>
        {/* no celular, o desenho rola na horizontal: a região recebe o foco do teclado (axe, scrollable-region-focusable) */}
        <div className="mapa-rolagem" tabIndex={0} role="region" aria-label={t.sec_mapa}>
          <Desenho m={m} t={t} idioma={idioma} />
        </div>
      </GraficoOuTabela>
      <details className="espaco">
        <summary>{t.mapa_linhas}</summary>
        <div className="tabela">
          <table>
            <caption className="rotulo">{t.mapa_linhas}</caption>
            <thead>
              <tr>
                <th scope="col">{t.tab_conta}</th>
                <th scope="col">{t.tab_descricao}</th>
                <th scope="col">{t.tab_linha_mapa}</th>
                <th scope="col">{t.tab_valor_mi}</th>
              </tr>
            </thead>
            <tbody>
              {m.linhas.map((l, i) => (
                <tr key={i}>
                  <th scope="row">{l.cd_conta ?? "—"}</th>
                  {/* a descrição como a companhia escreveu na DFC: dado literal, em português, fica como veio */}
                  <td lang="pt">{l.ds_conta ?? "—"}</td>
                  <td>{rotuloLinha(l, t)}</td>
                  <td>{milhoes(l.valor, idioma)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {m.linhas.some((l) => l.classe === "aplicacoes_financeiras") && <p className="discreto">{t.mapa_nota_aplicacoes}</p>}
      </details>
      <p className="discreto mapa-fonte">
        {fmt(t.mapa_fonte, {
          ex: m.exercicio,
          v: m.fonte.versao,
          d: fdata(m.fonte.entregue_em, idioma),
          arq: m.fonte.arquivo,
          sha: m.fonte.sha256 ?? "—",
        })}
        {m.linhas_repetidas_contadas_uma_vez > 0 && <> {fmt(t.mapa_repetidas, { n: m.linhas_repetidas_contadas_uma_vez })}</>}
      </p>
    </div>
  );
}

/** Os mapas de uma companhia (mapa/{cd}.json, gerado por `python -m chiocca.v2.mapa_do_dinheiro site`): null enquanto
 * carrega, "erro" sem o arquivo. A página da investigação desenha o mapa; a da empresa só põe o link de cada exercício. */
export function useMapas(cd: string): MapasDaCompanhia | null | "erro" {
  const [mapas, setMapas] = useState<MapasDaCompanhia | null | "erro">(null);
  useEffect(() => {
    setMapas(null);
    if (!/^\d{1,6}$/.test(cd)) return setMapas("erro");
    fetch(`${PREFIXO}/mapa/${cd}.json`)
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((x: MapasDaCompanhia) => setMapas(x))
      .catch(() => setMapas("erro"));
  }, [cd]);
  return mapas;
}

export default function MapaDoDinheiro({
  cd,
  exercicio,
  versaoUsada,
  t,
  idioma,
}: {
  cd: string;
  exercicio: number;
  versaoUsada: number | null;
  t: Textos;
  idioma: Idioma;
}) {
  const mapas = useMapas(cd);
  // o link "Mapa do dinheiro" da página da empresa abre a investigação em #mapa: a seção só tem altura depois do JSON
  useEffect(() => {
    if (mapas !== null && window.location.hash === "#mapa") document.getElementById("mapa")?.scrollIntoView();
  }, [mapas]);
  if (mapas === null) return <p className="discreto">{t.carregando}</p>;
  if (mapas === "erro") return <p className="discreto">{t.mapa_sem_dados}</p>;
  const m = mapas.exercicios[String(exercicio)];
  if (!m) {
    const depois = mapas.exercicios_entregues_depois_da_data_maxima.includes(exercicio);
    const repetida = mapas.exercicios_sem_mapa_conta_repetida_com_conteudo_diferente.includes(exercicio);
    return <p className="discreto">{depois ? t.mapa_versao_depois : repetida ? t.mapa_conta_repetida : t.mapa_sem_dados}</p>;
  }
  return <MapaDoAno m={m} versaoUsada={versaoUsada} t={t} idioma={idioma} />;
}
