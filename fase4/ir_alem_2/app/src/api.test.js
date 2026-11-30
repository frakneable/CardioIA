import { classificar } from './api'

const RESPOSTA = { classe: 'Cardiomegalia', probabilidade: 0.91, limiar: 0.41, modelo: 'resnet50', aviso: 'não é diagnóstico' }
const arquivo = () => new File([new Uint8Array([137, 80, 78, 71])], 'rx.png', { type: 'image/png' })

function resposta(status, corpo) {
  return Promise.resolve({ ok: status < 400, status, json: () => Promise.resolve(corpo) })
}

afterEach(() => vi.unstubAllGlobals())

test('envia o arquivo no campo imagem e devolve o resultado', async () => {
  const fetchFalso = vi.fn(() => resposta(200, RESPOSTA))
  vi.stubGlobal('fetch', fetchFalso)
  expect(await classificar(arquivo())).toEqual(RESPOSTA)
  const [url, opcoes] = fetchFalso.mock.calls[0]
  expect(url).toBe('/api/v1/classificar')
  expect(opcoes.method).toBe('POST')
  expect(opcoes.body.get('imagem').name).toBe('rx.png')
})

test('erro da API vira Error com a mensagem do servidor', async () => {
  vi.stubGlobal('fetch', vi.fn(() => resposta(400, { erro: 'o arquivo enviado não é uma imagem válida' })))
  await expect(classificar(arquivo())).rejects.toThrow('o arquivo enviado não é uma imagem válida')
})

test('falha de rede vira "Sem conexão com o servidor"', async () => {
  vi.stubGlobal('fetch', vi.fn(() => Promise.reject(new TypeError('Failed to fetch'))))
  await expect(classificar(arquivo())).rejects.toThrow('Sem conexão com o servidor')
})
