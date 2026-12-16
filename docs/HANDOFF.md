# Reconstrução do experimento

O repositório inclui o código e os CSVs da execução. Os bancos de
retomada ficam em `work/` na máquina de execução. A página usa apenas
dados versionados. O diário registra em ordem as decisões, as verificações
e os achados.

## Ambiente

A execução foi preparada em Python 3.14 e Node.js 24. O Python usa
a biblioteca padrão para a simulação e NumPy para o oráculo denso e o
bootstrap. Node.js monta a página a partir do diretório do repositório.

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements-verificacao.txt
& .\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Experimentos

Rode cada comando a partir da raiz. A varredura e o ensaio de referência
usam bancos locais e podem ser retomados com o mesmo comando. A varredura
confirma lotes de 32 entradas no SQLite. Até um lote em andamento pode
ser refeito na retomada. Para consultar o progresso, use `--estado` com
o mesmo caminho do banco.

```powershell
& .\.venv\Scripts\python.exe -m experimentos.varrer --db work/cartografia.sqlite --csv dados/trajetorias.csv --processos 2
& .\.venv\Scripts\python.exe -m experimentos.referencia --csv dados/referencia.csv
& .\.venv\Scripts\python.exe -m experimentos.testemunhas
& .\.venv\Scripts\python.exe -m experimentos.intervir
& .\.venv\Scripts\python.exe -m experimentos.analisar
& .\.venv\Scripts\python.exe -m experimentos.colapso
node web/build.mjs
```

O HTML gerado pode ser aberto direto do disco, e é o arquivo que entra
no GitHub Pages. No Windows, `ABRIR LABORATORIO.bat` faz as duas últimas
operações de montagem e abertura da página. As fontes ficam em `web/`.
O CSV principal e a análise podem ser reconstruídos sem Node.js.
Na pasta `dados/`, use `sha256sum -c SHA256SUMS` no Git Bash
para conferir os arquivos publicados. No PowerShell, o comando
`Get-FileHash` também calcula o SHA-256 de cada arquivo.

A figura estática usa Matplotlib 3.11.2. Depois do resumo,
instale essa dependência opcional e gere o PDF.

```powershell
& .\.venv\Scripts\python.exe -m pip install matplotlib==3.11.2
& .\.venv\Scripts\python.exe -m experimentos.figura
```

## Continuação até 16N

O ensaio usa um banco separado e reabre a execução pelas chaves
que faltarem. A biblioteca compilada recebe os sorteios do Python.
Instale o compilador na mesma venv e execute a partir da raiz.
No Windows de 64 bits, a compilação gera `work/anel.dll`.
Com `--motor python` o coletor usa a implementação de referência.

```powershell
& .\.venv\Scripts\python.exe -m pip install --only-binary=:all: ziglang==0.17.1
& .\.venv\Scripts\python.exe -m monitorado.nativo
& .\.venv\Scripts\python.exe -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe -m experimentos.varrer_16n --processos 2 --csv dados/trajetorias-16n.csv
& .\.venv\Scripts\python.exe -m experimentos.analisar_16n
& .\.venv\Scripts\python.exe -m experimentos.figura_16n
node web/build.mjs
```

Use `--estado` em `experimentos.varrer_16n` para ver o progresso.
Use `--somente-exportar` com o mesmo caminho do banco para
reexportar a coleta. O analisador verifica as chaves e as
leituras de 4N que coincidem com a primeira série.

## Continuação até 32N

Recompile o motor para incluir a evolução de 1.024 qubits.
O coletor guarda a execução em `work/ensaio-32n.sqlite`.
Use o mesmo comando de coleta para retomar, ou acrescente
`--estado` para consultar o número de trajetórias completas.

```powershell
& .\.venv\Scripts\python.exe -m monitorado.nativo
& .\.venv\Scripts\python.exe -m experimentos.varrer_32n --processos 2 --csv dados/trajetorias-32n.csv
& .\.venv\Scripts\python.exe -m experimentos.analisar_32n
& .\.venv\Scripts\python.exe -m experimentos.figura_32n
node web/build.mjs
```

O analisador compara as leituras compartilhadas de 8N e
16N com `dados/trajetorias-16n.csv`. O HTML incorpora os
dois ensaios, e o seletor de profundidade máxima controla o
gráfico e a tabela. O PDF usa o mesmo resumo da página.

## Continuação até 64N

Recompile a biblioteca para o motor de 2.048 qubits. O
plano guarda uma contagem por taxa. O banco da coleta
fica em `work/ensaio-64n.sqlite`. O próprio coletor usa
esse banco ao retomar com o mesmo comando.

```powershell
& .\.venv\Scripts\python.exe -m monitorado.nativo
& .\.venv\Scripts\python.exe -m experimentos.varrer_64n --processos 2 --csv dados/trajetorias-64n.csv
& .\.venv\Scripts\python.exe -m experimentos.analisar_64n
& .\.venv\Scripts\python.exe -m experimentos.figura_64n
node web/build.mjs
```

`--estado` mostra as contagens de trajetórias completas.
`--somente-exportar` usa o SQLite para regenerar o CSV.
A análise valida as observações de 16N e 32N que têm a
mesma chave em `dados/trajetorias-32n.csv`.

- [Diário das etapas](diario.md)
- [Protocolo de 16N](ensaio-16n.md)
- [Protocolo de 32N](ensaio-32n.md)
- [Protocolo de 64N](ensaio-64n.md)
- [Formato dos dados](../dados/README.md)
