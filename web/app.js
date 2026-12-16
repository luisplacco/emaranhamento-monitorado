const porId = id => document.getElementById(id);
const texto = (id, valor) => { porId(id).textContent = valor; };

function opcao(seletor, valor, rotulo) {
  const item = document.createElement("option");
  item.value = valor;
  item.textContent = rotulo;
  seletor.append(item);
}

const casos = porId("caso");
const tempo = porId("camada");
const agenda = porId("calendario");
const comparador = porId("testemunhas-grafico");
for (const [i, caso] of testemunhas.entries()) opcao(casos, i, porcento(caso.p_ppm / 1e6));
casos.value = "1";

function testemunhaAtual() {
  const cena = testemunhas[Number(casos.value)];
  const camada = Number(tempo.value);
  const i = camada - 1;
  texto("camada-valor", camada + " / " + cena.profundidade);
  texto("sa", cena.menor.entropias[i]);
  texto("sb", cena.maior.entropias[i]);
  texto("cota", cena.corte_por_camada[i]);
  mapaMedidas(agenda, cena, camada);
  const tipos = [
    ["Trajetória A", CORES[0], cena.menor.entropias, false],
    ["Trajetória B", CORES[1], cena.maior.entropias, false],
    ["Corte mínimo", "#444", cena.corte_por_camada, true],
  ];
  grafico(comparador, tipos.map(([nome, cor, valores, tracejado]) => ({
    nome, cor, tracejado, pontos: valores.map((y, j) => ({ x: j + 1, y }))
  })), { x0: 1, x1: cena.profundidade, y0: 0, y1: cena.n / 2, cursor: camada });
}

casos.addEventListener("change", () => {
  const cena = testemunhas[Number(casos.value)];
  tempo.max = cena.profundidade;
  tempo.value = tempo.max;
  testemunhaAtual();
});
tempo.addEventListener("input", testemunhaAtual);
porId("camada-final").addEventListener("click", () => {
  tempo.value = tempo.max;
  testemunhaAtual();
});

function iniciarEdicao() {
  if (!edicao) return;
  const medidas = porId("escolher-medida");
  const portas = porId("escolher-portas");
  for (const [i, item] of edicao.intervencoes.entries()) {
    opcao(medidas, i, "Camada " + item.camada + ", qubit " + item.qubit);
  }
  for (const [i] of edicao.sementes_portas.entries()) opcao(portas, i, "Sequência " + (i + 1));
  const primeiro = edicao.intervencoes.findIndex(item => item.deltas_s.includes(-1));
  if (primeiro >= 0) {
    medidas.value = String(primeiro);
    portas.value = String(edicao.intervencoes[primeiro].deltas_s.indexOf(-1));
  }

  function atualizar() {
    const ensaio = edicao.intervencoes[Number(medidas.value)];
    const i = Number(portas.value);
    const original = edicao.s_original[i];
    texto("edicao-s0", original);
    texto("edicao-s1", original + ensaio.deltas_s[i]);
    texto("edicao-c0", edicao.cota_original);
    texto("edicao-c1", ensaio.cota);
  }
  porId("edicao").hidden = false;
  porId("link-edicao").hidden = false;
  medidas.addEventListener("change", atualizar);
  portas.addEventListener("change", atualizar);
  atualizar();
}

function linhaTabela(textos) {
  const linha = document.createElement("tr");
  for (const valor of textos) {
    const celula = document.createElement("td");
    celula.textContent = valor;
    linha.append(celula);
  }
  return linha;
}

const nomes = {
  s: "Entropia de meia cadeia (bits)", i3: "Informação mútua tripartida (bits)",
  deriva_s: "Diferença pareada de entropia, 4N menos 2N (bits)",
  deriva_i3: "Diferença pareada de I₃, 4N menos 2N (bits)"
};

function iniciarVarredura() {
  const dados = resumo.condicoes.filter(c => c.grupo === "principal");
  if (dados.length === 0) return;
  porId("varredura").hidden = false;
  porId("link-varredura").hidden = false;
  const grupos = Map.groupBy(dados, c => c.n);
  const selecionado = new Set([32, 64, 128, 256].filter(n => grupos.has(n)));
  if (!selecionado.size) selecionado.add(dados[0].n);
  const observavel = porId("observavel");
  const curva = porId("curvas");
  const menorX = Math.min(...dados.map(r => r.p_ppm)) / 1e6;
  const maiorX = Math.max(...dados.map(r => r.p_ppm)) / 1e6;
  texto("n-trajetorias", numero(dados.reduce((total, item) => total + item.amostras, 0))
    + (resumo.parcial ? " trajetórias na prévia parcial. " : " trajetórias na varredura principal. ")
    + "Os intervalos usam " + numero(resumo.replicas) + " réplicas.");

  const formatarLinha = (item, [y, inf, sup]) => linhaTabela([
    item.n, porcento(item.p_ppm / 1e6), numero(y), numero(inf) + " a " + numero(sup), item.amostras
  ]);
  const grandes = resumo.condicoes.filter(c => c.grupo === "grande");
  if (grandes.length) {
    porId("exploracao").hidden = false;
    porId("grande-tabela").replaceChildren(...grandes.map(item => formatarLinha(item, item.s)));
  }

  function atualizar() {
    const campo = observavel.value;
    texto("legenda-varredura", nomes[campo]);
    const linhas = [];
    const series = [];
    for (const [i, [n, itens]] of [...grupos].entries()) {
      if (!selecionado.has(n)) continue;
      const pontos = itens.map(item => {
        const [y, inf, sup] = item[campo];
        linhas.push(formatarLinha(item, item[campo]));
        return { x: item.p_ppm / 1e6, y, inf, sup };
      });
      series.push({ nome: "N = " + n, cor: CORES[i % CORES.length], pontos, pontosVisiveis: true });
    }
    porId("curvas-tabela").replaceChildren(...linhas);
    const pontos = series.flatMap(s => s.pontos);
    const y0 = Math.floor(Math.min(0, ...pontos.map(p => p.inf)));
    const y1 = Math.ceil(Math.max(y0 + 1, ...pontos.map(p => p.sup)));
    grafico(curva, series, { x0: menorX, x1: Math.max(menorX + .001, maiorX),
      y0, y1, fmtX: porcento });
  }

  for (const [i, n] of [...grupos.keys()].entries()) {
    const rotulo = document.createElement("label");
    const caixa = document.createElement("input");
    caixa.type = "checkbox";
    caixa.checked = selecionado.has(n);
    rotulo.style.color = CORES[i % CORES.length];
    rotulo.append(caixa, " N = " + n);
    caixa.addEventListener("change", () => {
      if (caixa.checked) selecionado.add(n);
      else selecionado.delete(n);
      atualizar();
    });
    porId("tamanhos").append(rotulo);
  }
  observavel.addEventListener("change", atualizar);
  new ResizeObserver(atualizar).observe(curva);
  atualizar();
}

function iniciarCruzamentoLongo() {
  const ensaios = [
    { limite: 16, resumo: longa }, { limite: 32, resumo: longa32 }, { limite: 64, resumo: longa64 },
  ]
    .filter(e => e.resumo?.pares.length);
  if (!ensaios.length) return;
  const ensaio = porId("ensaio-cruzamento");
  const seletor = porId("par-cruzamento");
  const curva = porId("cruzamento-grafico");
  for (const [i, e] of ensaios.entries()) opcao(ensaio, i, "Até " + e.limite + "N");
  ensaio.value = String(ensaios.length - 1);
  porId("controle-ensaio-cruzamento").hidden = ensaios.length < 2;

  function preencherPares() {
    const { limite, resumo } = ensaios[Number(ensaio.value)];
    seletor.replaceChildren();
    for (const [i, par] of resumo.pares.entries()) opcao(seletor, i, par.tamanhos.join(" e "));
    seletor.value = String(resumo.pares.length - 1);
    porId("relatorio-cruzamento").href =
      "https://github.com/luisplacco/emaranhamento-monitorado/blob/main/docs/ensaio-" + limite + "n.md";
    atualizar();
  }

  function atualizar() {
    const par = ensaios[Number(ensaio.value)].resumo.pares[Number(seletor.value)];
    const marcos = Object.keys(par.tempos);
    porId("legenda-cruzamento-tempos").replaceChildren(...marcos.map((tempo, i) => {
      const item = document.createElement("span");
      item.style.color = CORES[i];
      item.textContent = "● " + tempo.toUpperCase();
      return item;
    }));
    const [a, b] = par.tamanhos;
    texto("legenda-cruzamento", "I₃(" + a + ") menos I₃(" + b + ") (bits)");
    const linhas = marcos.map(tempo => {
      const valores = par.tempos[tempo];
      const raiz = valores.raiz_central_unica_ppm;
      return linhaTabela([tempo.toUpperCase(), raiz === null ? "Ambíguo ou ausente" : porcento(raiz / 1e6),
        porcento(valores.frac_raiz_unica)]);
    });
    porId("cruzamento-tabela").replaceChildren(...linhas);
    const series = marcos.map((tempo, i) => ({
      nome: tempo.toUpperCase(), cor: CORES[i], pontosVisiveis: true, tracejado: i === 1,
      pontos: par.tempos[tempo].diferencas_i3.map(d => ({
        x: d.p_ppm / 1e6, y: d.media, inf: d.ic95[0], sup: d.ic95[1]
      }))
    }));
    const pontos = series.flatMap(s => s.pontos);
    grafico(curva, series, { x0: Math.min(...pontos.map(p => p.x)), x1: Math.max(...pontos.map(p => p.x)),
      y0: Math.min(-0.1, ...pontos.map(p => p.inf)), y1: Math.max(0.1, ...pontos.map(p => p.sup)),
      fmtX: porcento });
  }
  porId("link-cruzamento-longo").hidden = false;
  porId("cruzamento-longo").hidden = false;
  ensaio.addEventListener("change", preencherPares);
  seletor.addEventListener("change", atualizar);
  preencherPares();
  new ResizeObserver(atualizar).observe(curva);
}

function iniciarMemoria() {
  if (resumo.referencia.length === 0) return;
  porId("memoria").hidden = false;
  porId("link-memoria").hidden = false;
  const taxa = porId("taxa-memoria");
  const curva = porId("memoria-grafico");
  const porTaxa = Map.groupBy(resumo.referencia, r => r.p_ppm);
  for (const p of porTaxa.keys()) opcao(taxa, p, porcento(p / 1e6));
  if (porTaxa.has(160000)) taxa.value = "160000";

  function atualizar() {
    const condicoes = porTaxa.get(Number(taxa.value));
    const series = condicoes.map((c, i) => ({
      nome: "N = " + c.n, cor: CORES[i],
      pontos: c.sobrevivencia.map((y, j) => ({ x: j / 4, y }))
    }));
    porId("memoria-tabela").replaceChildren(...condicoes.map(c => linhaTabela([
      c.n, porcento(c.sobrevivencia.at(-1)), c.amostras
    ])));
    porId("legenda-memoria").replaceChildren(...series.map(s => {
      const legenda = document.createElement("span");
      legenda.style.color = s.cor;
      legenda.textContent = "● " + s.nome;
      return legenda;
    }));
    grafico(curva, series, { x0: 0, x1: 4, y0: 0, y1: 1, fmtY: porcento });
  }
  taxa.addEventListener("change", atualizar);
  new ResizeObserver(atualizar).observe(curva);
  atualizar();
}

new ResizeObserver(testemunhaAtual).observe(agenda);
testemunhaAtual();
iniciarEdicao();
iniciarVarredura();
iniciarCruzamentoLongo();
iniciarMemoria();
