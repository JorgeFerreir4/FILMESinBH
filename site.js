async function carregarFilmes() {
  try {
    const resposta = await fetch("./filmes.json");

    if (!resposta.ok) {
      throw new Error(`Erro HTTP: ${resposta.status}`);
    }

    const filmes = await resposta.json();
    renderizarFilmes(filmes);
  } catch (erro) {
    console.error("Falha ao carregar filmes.json:", erro);
  }
}

function renderizarFilmes(filmes) {
  const container = document.getElementById("lista-filmes");

  container.innerHTML = filmes
    .map((filme) => `<li>${filme.titulo ?? filme}</li>`)
    .join("");
}

carregarFilmes();