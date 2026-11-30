import { classificar } from './api';

const RESPOSTA = { classe: 'Cardiomegalia', probabilidade: 0.91, limiar: 0.48, modelo: 'resnet50', aviso: 'não é diagnóstico' };

function respostaFalsa(status, corpo) {
  return Promise.resolve({ ok: status < 400, status, json: () => Promise.resolve(corpo) });
}

// No celular, o FormData do React Native aceita {uri, name, type} como arquivo.
// O jest roda no Node, então usamos um FormData equivalente que guarda as partes.
class FormDataRN {
  constructor() { this.partes = []; }
  append(campo, valor) { this.partes.push({ campo, ...valor }); }
}
const FormDataOriginal = global.FormData;
beforeEach(() => { global.FormData = FormDataRN; });
afterEach(() => { delete global.fetch; global.FormData = FormDataOriginal; });

test('envia multipart com o campo imagem e devolve o resultado', async () => {
  global.fetch = jest.fn(() => respostaFalsa(200, RESPOSTA));
  const resultado = await classificar('file:///tmp/rx.png', 'http://192.168.0.10:5050/');
  expect(resultado).toEqual(RESPOSTA);
  const [url, opcoes] = global.fetch.mock.calls[0];
  expect(url).toBe('http://192.168.0.10:5050/api/v1/classificar');
  expect(opcoes.method).toBe('POST');
  const partes = opcoes.body.partes;
  expect(partes).toHaveLength(1);
  expect(partes[0].campo).toBe('imagem');
  expect(partes[0].uri).toBe('file:///tmp/rx.png');
  expect(partes[0].type).toBe('image/png');
});

test('erro da API vira Error com a mensagem do servidor', async () => {
  global.fetch = jest.fn(() => respostaFalsa(400, { erro: 'o arquivo enviado não é uma imagem válida' }));
  await expect(classificar('file:///tmp/laudo.pdf', 'http://x:5050')).rejects.toThrow('o arquivo enviado não é uma imagem válida');
});

test('falha de rede vira "Sem conexão com o servidor"', async () => {
  global.fetch = jest.fn(() => Promise.reject(new TypeError('Network request failed')));
  await expect(classificar('file:///tmp/rx.jpg', 'http://x:5050')).rejects.toThrow('Sem conexão com o servidor');
});
