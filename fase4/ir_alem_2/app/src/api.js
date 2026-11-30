// Cliente da API do protótipo (fase4/parte2/app/app.py):
// POST /api/v1/classificar com o arquivo no campo "imagem" (multipart/form-data).

export async function classificar(arquivo, baseUrl = '') {
  const form = new FormData()
  form.append('imagem', arquivo)

  let resposta
  try {
    resposta = await fetch(`${baseUrl.replace(/\/+$/, '')}/api/v1/classificar`, { method: 'POST', body: form })
  } catch {
    throw new Error('Sem conexão com o servidor')
  }
  const corpo = await resposta.json().catch(() => ({}))
  if (!resposta.ok) throw new Error(corpo.erro || `Erro ${resposta.status} no servidor`)
  return corpo
}
