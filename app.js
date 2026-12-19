async function carregar() {
  const resp = await fetch("coletores/filmes.json");
  const dados = await resp.json();
  const sessoes = dados.sessoes;

  const doDia = sessoes.filter(s => s.data ==="2026-12-19");
const grupos = {};

for (const s of doDia) {
  if (!grupos[s.cinema]) grupos[s.cinema] = {};
  if (!grupos[s.cinema][s.filme]) grupos[s.cinema][s.filme] = [];
  grupos[s.cinema][s.filme].push(s.horario);
}
const container = document.getElementById("filmes");
container.innerHTML = "";

for (const cinema in grupos) {
  const h2 = document.createElement("h2");
  h2.textContent = cinema;
  container.appendChild(h2);

  for (const filme in grupos[cinema]) {
    const h3 = document.createElement("h3");
    h3.textContent = filme;
    container.appendChild(h3);

    const horarios = grupos[cinema][filme].sort();
    const p = document.createElement("p");
    p.textContent = horarios.join(" · ");
    container.appendChild(p);
  }
}
}

carregar();