// Cliente da API do protótipo (fase4/parte2/app/app.py).
// POST /api/v1/classificar com o campo "imagem" em multipart/form-data.

function tipoDaImagem(uri) {
  const ext = uri.split('?')[0].split('.').pop().toLowerCase();
  return ext === 'png' ? 'image/png' : 'image/jpeg';
}

export async function classificar(uriImagem, baseUrl) {
  const form = new FormData();
  const tipo = tipoDaImagem(uriImagem);
  form.append('imagem', { uri: uriImagem, name: tipo === 'image/png' ? 'raio-x.png' : 'raio-x.jpg', type: tipo });

  let resposta;
  try {
    resposta = await fetch(`${baseUrl.replace(/\/+$/, '')}/api/v1/classificar`, { method: 'POST', body: form });
  } catch {
    throw new Error('Sem conexão com o servidor');
  }
  const corpo = await resposta.json().catch(() => ({}));
  if (!resposta.ok) {
    throw new Error(corpo.erro || `Erro ${resposta.status} no servidor`);
  }
  return corpo;
}
