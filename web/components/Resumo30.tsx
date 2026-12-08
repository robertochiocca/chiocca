"use client";

// "Resumo em 30 segundos" no topo da investigação (mudança 2 da proposta de UX, docs/ux-proposta.md, aprovada por
// Roberto em 30/11/2026): o selo, uma frase simples, uma régua por sinal com limite (o valor contra o limite escrito
// antes, com o texto ao lado para quem não vê cor), "o que quer dizer / o que não quer dizer", o caso público em uma
// linha e o aviso de que o risco e a qualidade são só contexto. Os números vêm do JSON da investigação (o valor, o
// alerta e o texto da regra, de onde sai o limite); nada é escrito à mão. O detalhe fica no resumo por família e nas
// seções, mais abaixo.
import { data as fdata, decimal, inteiro } from "@/lib/formato";
import { useIdioma } from "@/lib/idioma";
import { limiteDaRegra, posicoesNaRegua } from "@/lib/limiar.mjs";
import { fmt, TIPOS_DE_CASO, type Textos } from "@/lib/textos";
import type { Achado, CasoDoGabarito, Investigacao } from "@/lib/tipos";
import GraficoOuTabela from "./GraficoOuTabela";
import { Selo, type EstadoSelo } from "./Pecas";
import { temRegra } from "./Sinais";

/** O valor e o limite com as mesmas casas: índice com 2 (como o limite do M-score, −1,78), dias com 1 e p.p. com 2. */
function comUnidadeCurta(v: number, unidade: string, idioma: "pt" | "en"): string {
  const dias = unidade === "dias" || unidade === "days";
  const n = decimal(v, idioma, dias ? 1 : 2);
  return dias || unidade === "p.p." ? `${n} ${unidade}` : n;
}

/** A linha da tabela da régua: o sinal, o valor, o limite e a situação, com os mesmos números do desenho. */
function linhaDaRegua(a: Achado, idioma: "pt" | "en", t: Textos): string[] {
  const nome = a.rotulo ?? a.sinal;
  const v = a.valor.status === "ok" && typeof a.valor.valor === "number" ? a.valor.valor : null;
  const limite = limiteDaRegra(a.sinal, a.regra, idioma);
  if (v === null || a.alerta_v1 === null || a.alerta_v1 === undefined) return [nome, "—", "—", t.r30_nc_sinal];
  return [
    nome,
    comUnidadeCurta(v, a.unidade, idioma),
    limite !== null ? comUnidadeCurta(limite, a.unidade, idioma) : "—",
    a.alerta_v1 ? t.r30_passou : t.r30_dentro,
  ];
}

function Regua({ a }: { a: Achado }) {
  const { idioma, t } = useIdioma();
  const nome = a.rotulo ?? a.sinal;
  const v = a.valor.status === "ok" && typeof a.valor.valor === "number" ? a.valor.valor : null;
  const limite = limiteDaRegra(a.sinal, a.regra, idioma);
  if (v === null || a.alerta_v1 === null || a.alerta_v1 === undefined) {
    return (
      <li className="regua-sinal">
        <span className="regua-nome">{nome}</span>
        <span className="regua-texto">{t.r30_nc_sinal}</span>
      </li>
    );
  }
  const estado = a.alerta_v1 ? t.r30_passou : t.r30_dentro;
  const textoLimite = limite !== null ? ` · ${t.r30_limite} ${comUnidadeCurta(limite, a.unidade, idioma)}` : "";
  const texto = `${comUnidadeCurta(v, a.unidade, idioma)}${textoLimite} · ${estado}`;
  const pos = limite !== null ? posicoesNaRegua(v, limite) : null;
  return (
    <li className={a.alerta_v1 ? "regua-sinal passou" : "regua-sinal"}>
      <span className="regua-nome">{nome}</span>
      {pos && (
        <span className="regua" aria-hidden="true">
          <span className="regua-faixa" style={{ left: `${pos.limite}%` }} />
          <span className="regua-limite" style={{ left: `${pos.limite}%` }} />
          <span className="regua-valor" style={{ left: `${pos.valor}%` }} />
        </span>
      )}
      <span className="regua-texto">{texto}</span>
    </li>
  );
}

export default function Resumo30({ inv, casos }: { inv: Investigacao; casos: CasoDoGabarito[] | null }) {
  const { idioma, t } = useIdioma();
  const regras = (inv.achados.possivel_manipulacao ?? []).filter(temRegra);
  const calculaveis = regras.filter((a) => a.alerta_v1 === true || a.alerta_v1 === false);
  const passaram = regras.filter((a) => a.alerta_v1 === true);
  const estado: EstadoSelo = passaram.length ? "alerta" : calculaveis.length ? "sem_alerta" : "nao_calculavel";
  const n = inteiro(regras.length, idioma);
  const frase = passaram.length
    ? passaram.length === 1
      ? fmt(t.r30_alerta_1, { n })
      : fmt(t.r30_alerta_n, { d: inteiro(passaram.length, idioma), n })
    : calculaveis.length
      ? fmt(t.r30_sem_alerta, { n })
      : t.r30_nc;
  const ex = inv.exercicios[0]?.exercicio;
  const caso = casos?.[0];
  return (
    <section className="resumo-30" aria-labelledby="titulo-30s">
      <h2 id="titulo-30s">{t.r30_titulo}</h2>
      <p className="resumo-30-frase">
        <Selo estado={estado} /> {frase}
      </p>
      {regras.length > 0 && (
        <>
          <GraficoOuTabela
            legenda={t.r30_titulo}
            cabecalhos={[t.tab_sinal, t.tab_valor, t.tab_limite, t.tab_situacao]}
            linhas={regras.map((a) => linhaDaRegua(a, idioma, t))}
            t={t}
          >
            <ul className="reguas">
              {regras.map((a) => (
                <Regua key={a.id} a={a} />
              ))}
            </ul>
            <p className="discreto regua-legenda">{t.r30_regua}</p>
          </GraficoOuTabela>
        </>
      )}
      <div className="quer-dizer">
        <div className="quer">
          <h3>{t.r30_quer}</h3>
          <p>{passaram.length ? t.r30_quer_alerta : calculaveis.length ? t.r30_quer_sem : t.r30_quer_nc}</p>
        </div>
        <div className="nao-quer">
          <h3>{t.r30_nao_quer}</h3>
          <p>{passaram.length ? t.r30_nao_quer_alerta : t.r30_nao_quer_sem}</p>
        </div>
      </div>
      {caso && (
        <p className="resumo-30-caso">
          {fmt(caso.data_publica ? t.r30_caso : t.r30_caso_sem_data, {
            tipo: caso.tipo_evento.map((x) => (TIPOS_DE_CASO[idioma][x] ?? x).toLowerCase()).join(" · "),
            d: caso.data_publica ? fdata(caso.data_publica, idioma) : "",
          })}{" "}
          {caso.periodo_afetado &&
            ex !== undefined &&
            fmt(ex >= caso.periodo_afetado[0] && ex <= caso.periodo_afetado[1] ? t.caso_dentro : t.caso_fora, { ex })}
        </p>
      )}
      <p className="discreto">{t.r30_contexto}</p>
      <p>
        <a href="#resumo">{t.r30_detalhes}</a>
      </p>
    </section>
  );
}
