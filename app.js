const els = {
  lista: document.getElementById("lista-filmes"),
  resumo: document.getElementById("resumo"),
  busca: document.getElementById("busca-filme"),
  cinema: document.getElementById("filtro-cinema"),
  data: document.getElementById("filtro-data"),
};

let todasSessoes = [];

function escaparHtml(valor) {
  return String(valor ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function obterTitulo(item) {
  return item.titulo ?? item.filme ?? "Filme sem título";
}

function normalizarTitulo(titulo) {
  return String(titulo ?? "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/\s*\((leg|legendado|dub|dublado|3d|2d|imax|relancamento)\)\s*/gi, "")
    .replace(/\s+/g, " ")
    .trim()
    .toLowerCase();
}

function formatarGenero(genero) {
  if (Array.isArray(genero)) {
    return genero.filter(Boolean).join(", ");
  }
  return String(genero ?? "").trim();
}

function formatarRotuloSala(sala) {
  const texto = String(sala ?? "").trim();
  if (!texto) return "";
  return texto.toLowerCase().startsWith("sala ") ? texto : `Sala ${texto}`;
}

function preencherFiltros(sessoes) {
  els.cinema.length = 1;
  els.data.length = 1;

  const cinemas = [...new Set(sessoes.map((s) => s.cinema).filter(Boolean))].sort();
  const datas = [...new Set(sessoes.map((s) => s.data).filter(Boolean))].sort();

  for (const c of cinemas) {
    const opt = document.createElement("option");
    opt.value = c;
    opt.textContent = c;
    els.cinema.appendChild(opt);
  }

  for (const d of datas) {
    const opt = document.createElement("option");
    opt.value = d;
    opt.textContent = d;
    els.data.appendChild(opt);
  }
}

function filtrarSessoes() {
  const termo = normalizarTitulo(els.busca.value);
  const cinemaSelecionado = els.cinema.value;
  const dataSelecionada = els.data.value;

  return todasSessoes.filter((item) => {
    const bateFilme = !termo || normalizarTitulo(obterTitulo(item)).includes(termo);
    const bateCinema = cinemaSelecionado === "todos" || item.cinema === cinemaSelecionado;
    const bateData = dataSelecionada === "todas" || item.data === dataSelecionada;
    return bateFilme && bateCinema && bateData;
  });
}

function agruparPorFilme(sessoes) {
  const mapaFilmes = new Map();

  for (const s of sessoes) {
    const tituloOriginal = obterTitulo(s);
    const chaveFilme = normalizarTitulo(tituloOriginal);

    if (!mapaFilmes.has(chaveFilme)) {
      mapaFilmes.set(chaveFilme, {
        titulo: tituloOriginal,
        genero: formatarGenero(s.genero),
        classificacao: s.classificacao ?? "",
        grupos: new Map(),
      });
    }

    const entradaFilme = mapaFilmes.get(chaveFilme);

    if (!entradaFilme.genero && s.genero) {
      entradaFilme.genero = formatarGenero(s.genero);
    }
    if (!entradaFilme.classificacao && s.classificacao) {
      entradaFilme.classificacao = s.classificacao;
    }

    const chaveGrupo = `${s.data ?? ""}|${s.cinema ?? ""}|${s.sala ?? ""}|${s.idioma ?? ""}`;

    if (!entradaFilme.grupos.has(chaveGrupo)) {
      entradaFilme.grupos.set(chaveGrupo, {
        data: s.data ?? "",
        cinema: s.cinema ?? "",
        sala: s.sala ?? "",
        idioma: s.idioma ?? "",
        horarios: [],
      });
    }

    if (s.horario) {
      entradaFilme.grupos.get(chaveGrupo).horarios.push(s.horario);
    }
  }

  return [...mapaFilmes.values()];
}

function renderizar() {
  const filtradas = filtrarSessoes();
  const filmesAgrupados = agruparPorFilme(filtradas);

  els.resumo.textContent = `${filmesAgrupados.length} filme(s) • ${filtradas.length} sessão(ões) exibida(s)`;

  if (filmesAgrupados.length === 0) {
    els.lista.innerHTML = `
      <div class="estado-vazio">
        Nenhuma sessão encontrada com os filtros atuais.
      </div>
    `;
    return;
  }

  els.lista.innerHTML = filmesAgrupados
    .map((f) => {
      const badgesHtml = [
        f.genero ? `<span class="badge badge-destaque">${escaparHtml(f.genero)}</span>` : "",
        f.classificacao ? `<span class="badge">${escaparHtml(f.classificacao)}</span>` : "",
      ]
        .filter(Boolean)
        .join("");

      const blocosHtml = [...f.grupos.values()]
        .map((g) => {
          const horariosOrdenados = [...g.horarios].sort();
          const horariosHtml = horariosOrdenados
            .map((h) => `<span class="horario-tag">${escaparHtml(h)}</span>`)
            .join("");

          const detalhes = [
            `<strong>${escaparHtml(g.cinema)}</strong>`,
            formatarRotuloSala(g.sala) ? escaparHtml(formatarRotuloSala(g.sala)) : "",
            g.idioma ? escaparHtml(g.idioma) : "",
            g.data ? escaparHtml(g.data) : "",
          ]
            .filter(Boolean)
            .join(" • ");

          return `
            <div>
              <div class="sessao-bloco-info">${detalhes}</div>
              <div class="horarios">${horariosHtml}</div>
            </div>
          `;
        })
        .join("");

      return `
        <article class="card-filme">
          <h2 class="card-titulo">${escaparHtml(f.titulo)}</h2>
          ${badgesHtml ? `<div class="badges">${badgesHtml}</div>` : ""}
          <div class="sessoes-grupo">${blocosHtml}</div>
        </article>
      `;
    })
    .join("");
}

async function iniciar() {
  try {
    const resposta = await fetch(`./filmes.json?v=${Date.now()}`, {
      cache: "no-store",
    });
    if (!resposta.ok) {
      throw new Error(`HTTP ${resposta.status}`);
    }

    const dados = await resposta.json();
    todasSessoes = Array.isArray(dados) ? dados : (dados.filmes ?? []);

    preencherFiltros(todasSessoes);
    renderizar();
  } catch (erro) {
    console.error("Erro ao carregar filmes.json:", erro);
    els.resumo.textContent = "Erro ao carregar dados.";
    els.lista.innerHTML = `
      <div class="estado-vazio">
        Não foi possível carregar <code>./filmes.json</code> (${escaparHtml(erro.message)}).
      </div>
    `;
  }
}

els.busca.addEventListener("input", renderizar);
els.cinema.addEventListener("change", renderizar);
els.data.addEventListener("change", renderizar);

iniciar();