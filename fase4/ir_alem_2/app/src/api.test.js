import { classificar } from './api';

const RESPOSTA = { classe: 'Cardiomegalia', probabilidade: 0.91, limiar: 0.41, modelo: 'resnet50', aviso: 'não é diagnóstico' };

function respostaFalsa(status, corpo) {
  return Promise.resolve({ ok: status < 400, status, json: () => Promise.resolve(corpo) });
}

// No celular, o FormData do React Native aceita {uri, name, type} como arquivo.
// O jest roda no Node, então usamos um FormData equivalente que guarda as partes.
class FormDataFalso {
  constructor() { this.partes = []; }
  append(campo, valor, nome) { this.partes.push({ campo, valor, nome }); }
}
const FormDataOriginal = global.FormData;
beforeEach(() => { global.FormData = FormDataFalso; });
afterEach(() => { delete global.fetch; global.FormData = FormDataOriginal; });

test('celular: envia {uri, name, type} no campo imagem e devolve o resultado', async () => {
  global.fetch = jest.fn(() => respostaFalsa(200, RESPOSTA));
  const resultado = await classificar({ uri: 'file:///tmp/rx.png' }, 'http://192.168.0.10:5050/');
  expect(resultado).toEqual(RESPOSTA);
  const [url, opcoes] = global.fetch.mock.calls[0];
  expect(url).toBe('http://192.168.0.10:5050/api/v1/classificar');
  expect(opcoes.method).toBe('POST');
  const partes = opcoes.body.partes;
  expect(partes).toHaveLength(1);
  expect(partes[0].campo).toBe('imagem');
  expect(partes[0].valor).toEqual({ uri: 'file:///tmp/rx.png', name: 'raio-x.png', type: 'image/png' });
});

test('celular: usa o tipo e o nome informados pelo seletor de imagens', async () => {
  global.fetch = jest.fn(() => respostaFalsa(200, RESPOSTA));
  await classificar({ uri: 'content://media/123', mimeType: 'image/jpeg', fileName: 'exame.jpg' }, 'http://x:5050');
  const [parte] = global.fetch.mock.calls[0][1].body.partes;
  expect(parte.valor).toEqual({ uri: 'content://media/123', name: 'exame.jpg', type: 'image/jpeg' });
});

test('navegador: envia o File do seletor com o nome do arquivo', async () => {
  global.fetch = jest.fn(() => respostaFalsa(200, RESPOSTA));
  const arquivo = { tipo: 'File' };
  await classificar({ uri: 'blob:http://localhost:8081/abc', file: arquivo, fileName: 'rx.png' }, 'http://localhost:5050');
  const [parte] = global.fetch.mock.calls[0][1].body.partes;
  expect(parte.valor).toBe(arquivo);
  expect(parte.nome).toBe('rx.png');
});

test('navegador: sem File, converte a uri data:/blob: em Blob', async () => {
  const blob = { tipo: 'Blob' };
  global.fetch = jest.fn((url) => (url.startsWith('data:')
    ? Promise.resolve({ blob: () => Promise.resolve(blob) })
    : respostaFalsa(200, RESPOSTA)));
  await classificar({ uri: 'data:image/png;base64,AAAA', mimeType: 'image/png' }, 'http://localhost:5050');
  const [parte] = global.fetch.mock.calls[1][1].body.partes;
  expect(parte.valor).toBe(blob);
  expect(parte.nome).toBe('raio-x.png');
});

test('erro da API vira Error com a mensagem do servidor', async () => {
  global.fetch = jest.fn(() => respostaFalsa(400, { erro: 'o arquivo enviado não é uma imagem válida' }));
  await expect(classificar({ uri: 'file:///tmp/laudo.pdf' }, 'http://x:5050')).rejects.toThrow('o arquivo enviado não é uma imagem válida');
});

test('falha de rede vira mensagem de sem conexão', async () => {
  global.fetch = jest.fn(() => Promise.reject(new TypeError('Network request failed')));
  await expect(classificar({ uri: 'file:///tmp/rx.jpg' }, 'http://x:5050')).rejects.toThrow('Sem conexão com o servidor');
});
