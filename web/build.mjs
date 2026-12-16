import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";

const raiz = new URL("../", import.meta.url);
const ler = caminho => readFileSync(new URL(caminho, raiz), "utf8");
const lerJSON = caminho => JSON.parse(ler(caminho));
const analise = process.argv[2] ?? "dados/resumo.json";
const resumo = existsSync(new URL(analise, raiz)) ? lerJSON(analise) : { condicoes: [], referencia: [] };
const testemunhas = lerJSON("dados/testemunhas.json");
const dadosEdicao = "dados/intervencoes.json";
const edicao = existsSync(new URL(dadosEdicao, raiz)) ? lerJSON(dadosEdicao) : null;
const dadosLongos = "dados/resumo-16n.json";
const longa = existsSync(new URL(dadosLongos, raiz)) ? lerJSON(dadosLongos) : null;
const dados32n = "dados/resumo-32n.json";
const longa32 = existsSync(new URL(dados32n, raiz)) ? lerJSON(dados32n) : null;
const dados64n = "dados/resumo-64n.json";
const longa64 = existsSync(new URL(dados64n, raiz)) ? lerJSON(dados64n) : null;
const js = '"use strict";\nconst resumo = ' + JSON.stringify(resumo)
  + ";\nconst testemunhas = " + JSON.stringify(testemunhas)
  + ";\nconst edicao = " + JSON.stringify(edicao)
  + ";\nconst longa = " + JSON.stringify(longa)
  + ";\nconst longa32 = " + JSON.stringify(longa32)
  + ";\nconst longa64 = " + JSON.stringify(longa64)
  + ";\n" + ler("web/graficos.js") + "\n" + ler("web/app.js");
const html = ler("web/index.html").replace("/* ESTILO */", () => ler("web/estilo.css"))
  .replace("/* APP */", () => js);
mkdirSync(new URL("dist/", raiz), { recursive: true });
writeFileSync(new URL("dist/emaranhamento.html", raiz), html);
console.log("Abra dist/emaranhamento.html no navegador.");
