// Cliente da API do protótipo (fase4/parte2/app/app.py).
// POST /api/v1/classificar com o campo "imagem" em multipart/form-data.
//
// `imagem` é o asset devolvido pelo expo-image-picker:
//   - no celular (Android/iOS) ele tem `uri` (file://...), e o FormData do React Native
//     aceita {uri, name, type} como arquivo;
//   - no navegador (Expo web) ele traz também `file` (um File de verdade); sem `file`,
//     a `uri` é um blob:/data: que convertemos em Blob.

function tipoDaImagem(imagem) {
  if (imagem.mimeType) return imagem.mimeType;
  const ext = imagem.uri.split('?')[0].split('.').pop().toLowerCase();
  return ext === 'png' ? 'image/png' : 'image/jpeg';
}

function nomeDoArquivo(imagem, tipo) {
  return imagem.fileName || (tipo === 'image/png' ? 'raio-x.png' : 'raio-x.jpg');
}

async function parteDaImagem(imagem) {
  const tipo = tipoDaImagem(imagem);
  const nome = nomeDoArquivo(imagem, tipo);
  if (imagem.file) return [imagem.file, nome];
  if (/^(blob|data):/.test(imagem.uri)) return [await (await fetch(imagem.uri)).blob(), nome];
  return [{ uri: imagem.uri, name: nome, type: tipo }];
}

export async function classificar(imagem, baseUrl) {
  const form = new FormData();
  form.append('imagem', ...(await parteDaImagem(imagem)));

  let resposta;
  try {
    resposta = await fetch(`${baseUrl.replace(/\/+$/, '')}/api/v1/classificar`, { method: 'POST', body: form });
  } catch {
    throw new Error('Sem conexão com o servidor. Confira o endereço e se o Flask está rodando.');
  }
  const corpo = await resposta.json().catch(() => ({}));
  if (!resposta.ok) {
    throw new Error(corpo.erro || `Erro ${resposta.status} no servidor`);
  }
  return corpo;
}
