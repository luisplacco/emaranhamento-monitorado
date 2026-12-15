const CORES = ["#185486", "#ab461f", "#21745a", "#7a4c87", "#745308", "#963849", "#404b54"];
const fixo = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 2 });
const numero = v => fixo.format(v);
const porcento = p => numero(100 * p) + "%";

function prepararCanvas(canvas) {
  const w = canvas.clientWidth;
  const h = canvas.clientHeight;
  if (w < 60 || h < 60) return null;
  const escala = Math.min(3, window.devicePixelRatio || 1);
  canvas.width = Math.round(w * escala);
  canvas.height = Math.round(h * escala);
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;
  ctx.scale(escala, escala);
  ctx.font = "12px system-ui, sans-serif";
  return { ctx, w, h };
}

function grafico(canvas, series, { x0, x1, y0, y1, fmtX = numero, fmtY = numero, cursor }) {
  const desenho = prepararCanvas(canvas);
  if (!desenho) return;
  const { ctx, w, h } = desenho;
  const X = x => 49 + (x - x0) / (x1 - x0) * (w - 66);
  const Y = y => h - 26 - (y - y0) / (y1 - y0) * (h - 42);
  ctx.fillStyle = "#333";
  for (let i = 0; i <= 4; i++) {
    const y = y0 + i * (y1 - y0) / 4;
    const x = x0 + i * (x1 - x0) / 4;
    ctx.textAlign = "right";
    ctx.fillText(fmtY(y), X(x0) - 5, Y(y) + 4);
    ctx.textAlign = "center";
    ctx.fillText(fmtX(x), X(x), h - 8);
    ctx.strokeStyle = "#ddd";
    ctx.beginPath();
    ctx.moveTo(X(x0), Y(y));
    ctx.lineTo(X(x1), Y(y));
    ctx.stroke();
  }
  if (y0 < 0 && y1 > 0) {
    ctx.strokeStyle = "#929292";
    ctx.beginPath();
    ctx.moveTo(X(x0), Y(0));
    ctx.lineTo(X(x1), Y(0));
    ctx.stroke();
  }
  for (const serie of series) {
    const { cor, pontos } = serie;
    ctx.strokeStyle = cor;
    ctx.fillStyle = cor;
    ctx.lineWidth = 1.6;
    ctx.setLineDash(serie.tracejado ? [5, 4] : []);
    ctx.beginPath();
    for (const [i, p] of pontos.entries()) {
      if (i === 0) ctx.moveTo(X(p.x), Y(p.y));
      else ctx.lineTo(X(p.x), Y(p.y));
    }
    ctx.stroke();
    ctx.setLineDash([]);
    for (const p of pontos) {
      if (p.inf !== undefined) {
        ctx.beginPath();
        ctx.moveTo(X(p.x), Y(p.inf));
        ctx.lineTo(X(p.x), Y(p.sup));
        for (const y of [p.inf, p.sup]) {
          ctx.moveTo(X(p.x) - 2, Y(y));
          ctx.lineTo(X(p.x) + 2, Y(y));
        }
        ctx.stroke();
      }
      if (serie.pontosVisiveis) {
        ctx.beginPath();
        ctx.arc(X(p.x), Y(p.y), 2.5, 0, 2 * Math.PI);
        ctx.fill();
      }
    }
  }
  if (cursor !== undefined) {
    ctx.strokeStyle = "#222";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(X(cursor), Y(y0));
    ctx.lineTo(X(cursor), Y(y1));
    ctx.stroke();
  }
  canvas.setAttribute("aria-label", series.map(s => s.nome).join(", ") || "Nenhuma série selecionada");
}

function mapaMedidas(canvas, cena, camada) {
  const desenho = prepararCanvas(canvas);
  if (!desenho) return;
  const { ctx, w, h } = desenho;
  const esquerda = 35;
  const topo = 10;
  const dx = (w - esquerda - 10) / cena.profundidade;
  const dy = (h - topo - 26) / cena.n;
  ctx.fillStyle = "#eee";
  ctx.fillRect(esquerda, topo, dx * cena.profundidade, dy * cena.n);
  ctx.fillStyle = "#333";
  cena.medidas.forEach((mascara, t) => {
    for (let q = 0; q < cena.n; q++) {
      if (mascara & (1 << q)) {
        ctx.fillRect(esquerda + t * dx, topo + q * dy, dx, dy);
      }
    }
  });
  ctx.fillStyle = "#b12620";
  for (const [t, q] of cena.fios_do_corte_final) {
    ctx.fillRect(esquerda + t * dx, topo + q * dy, dx, dy);
  }
  ctx.strokeStyle = "#185486";
  ctx.lineWidth = 1.5;
  ctx.strokeRect(esquerda + (camada - 1) * dx, topo, dx, dy * cena.n);
  ctx.fillStyle = "#333";
  ctx.textAlign = "right";
  for (const q of [0, cena.n / 2, cena.n - 1]) ctx.fillText(numero(q), esquerda - 5, topo + (q + 0.7) * dy);
  ctx.textAlign = "center";
  for (const t of [1, Math.round(cena.profundidade / 2), cena.profundidade]) {
    ctx.fillText(numero(t), esquerda + (t - 0.5) * dx, h - 7);
  }
  canvas.setAttribute("aria-label", "Mapa das medidas de " + cena.n + " qubits. Camada selecionada " + camada);
}
