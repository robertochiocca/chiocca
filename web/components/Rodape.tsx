"use client";

// Rodapé de todas as telas: o aviso completo (o destino do "Saiba mais" do aviso curto do celular), a licença dos dados
// com o pedido para avisar de erros (decisão de Roberto de 25/12/2026) e os links para a página "Estado do Chiocca", a
// autópsia da Americanas, o repositório e a ficha do motor, na língua escolhida.
import Link from "next/link";
import { AVISO } from "@/lib/contrato.mjs";
import { useIdioma } from "@/lib/idioma";
import { linkFicha } from "./Topo";

/** O repositório e a licença dos dados abertos da CVM, como o portal dela a publica (dados.cvm.gov.br). */
const GITHUB = "https://github.com/robertochiocca/chiocca";
const ODBL = "https://opendatacommons.org/licenses/odbl/";

/** "Dados abertos da CVM, sob a licença ODbL. Achou um erro? Abra uma Issue no GitHub.", com os dois links. */
function LicencaEErros() {
  const { t } = useIdioma();
  const [antes, meio, fim] = t.rodape_licenca.split(/\{odbl\}|\{issue\}/);
  return (
    <p className="wrap rodape-licenca">
      {antes}
      <a href={ODBL} rel="noopener noreferrer" target="_blank">
        ODbL
      </a>
      {meio}
      <a href={`${GITHUB}/issues`} rel="noopener noreferrer" target="_blank">
        {t.rodape_issue}
      </a>
      {fim}
    </p>
  );
}

export default function Rodape() {
  const { idioma, t } = useIdioma();
  return (
    <footer>
      <p id="aviso-completo" className="wrap aviso-rodape" role="note">
        <strong>{t.aviso_rotulo}:</strong> {AVISO[idioma]}
      </p>
      <LicencaEErros />
      <div className="wrap rodape">
        <span>Chiocca</span>
        <Link href="/estado-do-chiocca">{t.nav_estado}</Link>
        <Link href="/autopsia-da-americanas">{t.nav_autopsia}</Link>
        <a href={GITHUB} rel="noopener noreferrer" target="_blank">
          {t.rodape_repositorio} ↗
        </a>
        <a href={linkFicha(idioma)} rel="noopener noreferrer" target="_blank">
          {t.nav_ficha} ↗
        </a>
      </div>
    </footer>
  );
}
