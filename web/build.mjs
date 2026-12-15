import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";

const raiz = new URL("../", import.meta.url);
const ler = caminho => readFileSync(new URL(caminho, raiz), "utf8");
const lerJSON = caminho => JSON.parse(ler(caminho));
const analise = process.argv[2] ?? "dados/resumo.json";
const resumo = existsSync(new URL(analise, raiz)) ? lerJSON(analise) : { condicoes: [], referencia: [] };
const testemunhas = lerJSON("dados/testemunhas.json");
const dadosEdicao = "dados/intervencoes.json";
const edicao = existsSync(new URL(dadosEdicao, raiz)) ? lerJSON(dadosEdicao) : null;
const js = '"use strict";\nconst resumo = ' + JSON.stringify(resumo)
  + ";\nconst testemunhas = " + JSON.stringify(testemunhas)
  + ";\nconst edicao = " + JSON.stringify(edicao)
  + ";\n" + ler("web/graficos.js") + "\n" + ler("web/app.js");
const html = ler("web/index.html").replace("/* ESTILO */", () => ler("web/estilo.css"))
  .replace("/* APP */", () => js);
mkdirSync(new URL("dist/", raiz), { recursive: true });
writeFileSync(new URL("dist/emaranhamento.html", raiz), html);
console.log("Abra dist/emaranhamento.html no navegador.");
