import { useEffect, useState } from 'react'
import { classificar } from './api'

function horaAgora() {
  return new Date().toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })
}

export default function App() {
  const [arquivo, setArquivo] = useState(null)
  const [previa, setPrevia] = useState(null)
  const [resultado, setResultado] = useState(null)
  const [erro, setErro] = useState(null)
  const [carregando, setCarregando] = useState(false)
  const [hora, setHora] = useState(horaAgora)

  useEffect(() => {
    const id = setInterval(() => setHora(horaAgora()), 30_000)
    return () => clearInterval(id)
  }, [])

  function escolher(evento) {
    const novo = evento.target.files?.[0]
    if (!novo) return
    setArquivo(novo)
    setPrevia(URL.createObjectURL(novo))
    setResultado(null)
    setErro(null)
  }

  async function analisar() {
    setCarregando(true)
    setErro(null)
    try {
      setResultado(await classificar(arquivo))
    } catch (e) {
      setResultado(null)
      setErro(e.message)
    } finally {
      setCarregando(false)
    }
  }

  const positivo = resultado?.classe === 'Cardiomegalia'
  const pct = resultado ? Math.round(resultado.probabilidade * 100) : 0

  return (
    <div className="palco">
      <div className="palco-topo">
        <h1>App CardioIA no celular (simulação)</h1>
        <p>Simulação do app mobile no navegador: a tela consome a mesma API do protótipo da Parte 2</p>
      </div>

      <div className="celular">
        <div className="status" aria-hidden="true">
          <span>{hora}</span>
          <svg width="24" height="12" viewBox="0 0 24 12" fill="none">
            <rect x="0.5" y="0.5" width="20" height="11" rx="3" stroke="currentColor" />
            <rect x="2.5" y="2.5" width="14" height="7" rx="1.5" fill="currentColor" />
            <rect x="22" y="4" width="2" height="4" rx="1" fill="currentColor" />
          </svg>
        </div>
        <header className="cabecalho">
          <span className="avatar" aria-hidden="true">♥</span>
          <div>
            <p className="nome">CardioIA</p>
            <p className="sub">raio-X de tórax · cardiomegalia</p>
          </div>
        </header>

        <main className="conteudo">
          <label className="botao secundario">
            {arquivo ? 'Trocar raio-X' : 'Escolher raio-X'}
            <input type="file" accept="image/png,image/jpeg" onChange={escolher} aria-label="Escolher raio-X" hidden />
          </label>

          {previa && <img className="previa" src={previa} alt="Raio-X escolhido" />}

          <button className="botao" onClick={analisar} disabled={!arquivo || carregando}>
            {carregando ? 'Analisando…' : 'Analisar'}
          </button>

          {erro && <p className="erro" role="alert">{erro}</p>}

          {resultado && (
            <section className={`cartao ${positivo ? 'positivo' : 'negativo'}`}>
              <h2>{resultado.classe}</h2>
              <p>Probabilidade de cardiomegalia: <strong>{pct}%</strong></p>
              <div className="barra"><div style={{ width: `${pct}%` }} /></div>
              <p className="detalhe">Limiar {Math.round(resultado.limiar * 100)}% · modelo {resultado.modelo}</p>
              <p className="aviso">{resultado.aviso}</p>
            </section>
          )}
        </main>
      </div>
    </div>
  )
}
