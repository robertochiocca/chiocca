"use client";

// "Estado do Chiocca" (texto aprovado por Roberto em 24 e 25/12/2026, docs/estado-do-chiocca-proposta.md, seção a): o que
// está comprovado, o que não está e o que está em teste, o selo de cada alerta e as próximas datas. Cada número e
// cada data vêm do JSON da rota /estado-do-chiocca (na demonstração estática, demo/estado-do-chiocca.json), que os
// lê dos JSON versionados (chiocca/v2/estado.py); nada é escrito à mão. A página não repete "Como o motor foi
// testado": aponta para ela.
import { useEffect, useState } from "react";
import { FraseComLink } from "@/components/Pecas";
import SeloDeProva, { NotaDoSelo } from "@/components/SeloDeProva";
import { api, FalhaApi } from "@/lib/api";
import { data as fdata, decimal, inteiro, pct } from "@/lib/formato";
import { useIdioma } from "@/lib/idioma";
import { fmt } from "@/lib/textos";
import type { EstadoDoChiocca, SeloDeProva as TipoSelo } from "@/lib/tipos";

/** As datas da tabela "Próximas datas", na ordem do calendário (a do invariante já passou e fica no texto). */
const PROXIMAS = ["corte_das_demonstracoes_de_2026", "avaliacao_secundaria", "ultimo_dia_dos_casos", "gabarito_parte_2"];

export default function PaginaEstado() {
  const { idioma, t } = useIdioma();
  const [e, setE] = useState<EstadoDoChiocca | null>(null);
  const [erro, setErro] = useState<string | null>(null);
  useEffect(() => {
    api
      .estado()
      .then(setE)
      .catch((x) => setErro(x instanceof FalhaApi ? x.message : t.erro));
  }, [t]);
  if (erro) return <p className="erro">{erro}</p>;
  if (!e) return <p className="discreto">{t.carregando}</p>;
  const i = (v: number) => inteiro(v, idioma);
  const d = (iso: string) => fdata(iso, idioma);
  const quando = Object.fromEntries(e.datas.map((x) => [x.id, x.data]));
  const e1 = e.estudo_1;
  const teste = e.teste_exploratorio;
  const novas = e.candidatas_a_sinal_novo;
  const outras = e.candidatas_medidas_depois;
  const [a2, b2] = [e.estudo_2.exercicios[0], e.estudo_2.exercicios[e.estudo_2.exercicios.length - 1]];
  const c2 = e.estudo_2.ano_das_demonstracoes_seguintes;
  // Onde está cada selo hoje: as regras com ele, pelo grupo; nenhuma, "Nenhum alerta, hoje".
  const onde = (s: TipoSelo) => {
    const grupos = new Set(e.regras.filter((r) => r.selo === s).map((r) => r.grupo));
    if (!grupos.size) return t.estado_onde_nenhum;
    return [...grupos].map((g) => (g === "nao_financeira" ? t.estado_onde_nf : t.estado_onde_fin)).join("; ");
  };
  return (
    <>
      <h1>{t.estado_titulo}</h1>
      <p className="rotulo">{t.estado_sub}</p>

      <section className="secao" aria-labelledby="titulo-e">
        <h2 id="titulo-e">{t.estado_h_e}</h2>
        <p>{t.estado_e}</p>
      </section>

      <section className="secao" aria-labelledby="titulo-objetivo">
        <h2 id="titulo-objetivo">{t.estado_h_objetivo}</h2>
        <p>{t.estado_objetivo}</p>
      </section>

      <section className="secao" aria-labelledby="titulo-nao-e">
        <h2 id="titulo-nao-e">{t.estado_h_nao_e}</h2>
        <ul>
          <li>{t.estado_nao_e_1}</li>
          <li>{t.estado_nao_e_2}</li>
          <li>{t.estado_nao_e_3}</li>
        </ul>
      </section>

      <section className="secao" aria-labelledby="titulo-comprovado">
        <h2 id="titulo-comprovado">{t.estado_h_comprovado}</h2>
        <ul>
          <li>
            <strong>{t.estado_comprovado_1_titulo}</strong>{" "}
            {fmt(t.estado_comprovado_1, {
              d: d(e.invariante.data),
              i: i(e.invariante.empresa_anos_iguais),
              n: i(e.invariante.empresa_anos),
            })}
          </li>
          <li>
            <strong>{t.estado_comprovado_2_titulo}</strong>{" "}
            {fmt(t.estado_comprovado_2, { d: d(e.reproducao_do_estudo_1.data), n: i(e.reproducao_do_estudo_1.comparados) })}
          </li>
        </ul>
        <p>{t.estado_comprovado_fecho}</p>
      </section>

      <section className="secao" aria-labelledby="titulo-nao-comprovado">
        <h2 id="titulo-nao-comprovado">{t.estado_h_nao_comprovado}</h2>
        <p>{fmt(t.estado_nao_comprovado, { a: e1.primeiro_exercicio, b: e1.ultimo_exercicio })}</p>
        <ul>
          <li>{fmt(t.estado_nc_1, { a: i(e1.acertados), n: i(e1.acertaveis) })}</li>
          <li>{fmt(t.estado_nc_2, { e: decimal(e1.esperado_ao_acaso, idioma, 2), a: i(e1.acertados), p: pct(e1.p_ao_acaso, idioma) })}</li>
          <li>{fmt(t.estado_nc_3, { t: pct(e1.taxa_de_alerta_nao_financeiras, idioma) })}</li>
          <li>
            {fmt(t.estado_nc_4, {
              x: decimal(e1.alarmes_por_acerto_nf, idioma, 1),
              q: pct(e1.regra_boba.percentil_superior, idioma, 0),
              b: i(e1.regra_boba.acertados),
              y: decimal(e1.regra_boba.alarmes_por_acerto, idioma, 1),
            })}
          </li>
        </ul>
        <p>
          <FraseComLink texto={t.estado_nc_fecho} href="/como-o-motor-foi-testado" rotulo={t.nav_testado} />
        </p>
        <p>
          {fmt(t.estado_nc_teste, {
            d: d(teste.data),
            n: i(teste.empresa_anos),
            a: teste.primeiro_exercicio,
            b: teste.ultimo_exercicio,
          })}
        </p>
        <p>
          {fmt(t.estado_nc_candidatas, {
            d: d(novas.data),
            v: novas.por_extenso[idioma],
            a: novas.primeiro_exercicio,
            b: novas.ultimo_exercicio,
          })}
        </p>
        <p>
          {fmt(t.estado_nc_outras, {
            t: outras.testes_por_extenso[idioma],
            d: d(outras.data),
            v: outras.por_extenso[idioma],
            a: outras.primeiro_exercicio,
            b: outras.ultimo_exercicio,
          })}
        </p>
      </section>

      <section className="secao" aria-labelledby="titulo-em-teste">
        <h2 id="titulo-em-teste">{t.estado_h_em_teste}</h2>
        <p>
          {fmt(t.estado_et_1, {
            a: a2,
            b: b2,
            c: c2,
            d: d(e.estudo_2.lista_lacrada_em),
            v: e.estudo_2.republicacoes_vistas_antes_do_lacre.por_extenso[idioma],
          })}
        </p>
        <p>{fmt(t.estado_et_2, { d: d(quando.avaliacao_secundaria) })}</p>
        <ul>
          <li>{t.estado_et_3}</li>
          <li>{t.estado_et_4}</li>
        </ul>
        <p>
          {fmt(t.estado_et_sim, {
            p: pct(e.estudo_2.simulacao.as_duas_conclusoes_juntas, idioma, 0),
            q: pct(e.estudo_2.simulacao.com_a_regra_boba_tambem_ligada, idioma, 0),
          })}
        </p>
        <p>{fmt(t.estado_et_5, { d: d(quando.gabarito_parte_2), f: d(quando.ultimo_dia_dos_casos) })}</p>
      </section>

      <section className="secao" aria-labelledby="titulo-selos">
        <h2 id="titulo-selos">{t.estado_h_selos}</h2>
        <div className="tabela cartao" tabIndex={0} role="region" aria-label={t.estado_h_selos}>
          <table>
            <thead>
              <tr>
                <th scope="col">{t.estado_tab_selo}</th>
                <th scope="col">{t.estado_tab_onde}</th>
                <th scope="col">{t.estado_tab_quer_dizer}</th>
              </tr>
            </thead>
            <tbody>
              {e.selos.map((s) => (
                <tr key={s}>
                  <td>
                    <SeloDeProva selo={s} />
                  </td>
                  <td>
                    {onde(s)}
                    {e.regras.some((r) => r.selo === s) && (
                      <div className="discreto">
                        <NotaDoSelo selos={[s]} />
                      </div>
                    )}
                  </td>
                  <td>{t.estado_quer_dizer[s]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="secao" aria-labelledby="titulo-datas">
        <h2 id="titulo-datas">{t.estado_h_datas}</h2>
        <div className="tabela cartao" tabIndex={0} role="region" aria-label={t.estado_h_datas}>
          <table>
            <thead>
              <tr>
                <th scope="col">{t.estado_tab_data}</th>
                <th scope="col">{t.estado_tab_acontece}</th>
              </tr>
            </thead>
            <tbody>
              {PROXIMAS.filter((id) => quando[id] && t.estado_datas[id]).map((id) => (
                <tr key={id}>
                  <td>{fmt(t.estado_datas[id].quando, { d: d(quando[id]) })}</td>
                  <td>{fmt(t.estado_datas[id].texto, { b: b2, c: c2 })}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <p className="discreto">{t.estado_fecho}</p>
    </>
  );
}
