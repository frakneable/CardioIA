import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import App from './App'

const arquivo = () => new File([new Uint8Array([137, 80, 78, 71])], 'rx.png', { type: 'image/png' })

beforeEach(() => { globalThis.URL.createObjectURL = vi.fn(() => 'blob:previa') })
afterEach(() => vi.unstubAllGlobals())

test('mostra que é uma simulação de celular', () => {
  render(<App />)
  expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('(simulação)')
  expect(screen.getByRole('button', { name: 'Analisar' })).toBeDisabled()
})

test('escolhe o raio-X, analisa e mostra a categoria com a probabilidade', async () => {
  vi.stubGlobal('fetch', vi.fn(() => Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(
    { classe: 'Cardiomegalia', probabilidade: 0.957, limiar: 0.41, modelo: 'resnet50', aviso: 'Protótipo acadêmico (FIAP), não é diagnóstico.' }) })))
  render(<App />)
  await userEvent.upload(screen.getByLabelText('Escolher raio-X'), arquivo())
  expect(screen.getByAltText('Raio-X escolhido')).toHaveAttribute('src', 'blob:previa')
  await userEvent.click(screen.getByRole('button', { name: 'Analisar' }))
  expect(await screen.findByRole('heading', { name: 'Cardiomegalia' })).toBeInTheDocument()
  expect(screen.getByText('96%')).toBeInTheDocument()
  expect(screen.getByText(/não é diagnóstico/)).toBeInTheDocument()
})

test('mostra o erro do servidor na tela', async () => {
  vi.stubGlobal('fetch', vi.fn(() => Promise.resolve({ ok: false, status: 400, json: () => Promise.resolve({ erro: 'o arquivo enviado não é uma imagem válida' }) })))
  render(<App />)
  await userEvent.upload(screen.getByLabelText('Escolher raio-X'), arquivo())
  await userEvent.click(screen.getByRole('button', { name: 'Analisar' }))
  expect(await screen.findByRole('alert')).toHaveTextContent('não é uma imagem válida')
})
