# Emaranhamento monitorado

Circuitos quânticos locais em um anel intercalam portas que espalham o
emaranhamento e medidas que podem desfazê-lo. O simulador acompanha estados
estabilizadores, uma representação que permite estudar cadeias grandes sem
guardar todas as amplitudes do estado.

## Resultados

Até 32N, o par de **512 e 1.024 qubits** apresentou cruzamento
em **16,25%** nas curvas médias. A raiz foi única em 69,38% das
réplicas. Em 16N, a diferença entre as médias formou um platô
entre 16,5% e 17%. [Experimento até 32N](docs/ensaio-32n.md) ·
[Figura dos dois tamanhos](dados/figura-32n.pdf)

A continuação até 16N comparou os anéis de 256 e 512 qubits.
O cruzamento de I₃ ficou em **15,99%** após 8.192 camadas no
anel maior. O intervalo de 95% da raiz única foi de 15,89% a
16,29%. [Experimento até 16N](docs/ensaio-16n.md) ·
[Figura do cruzamento](dados/figura-16n.pdf)

A varredura reúne 11.668 trajetórias, com uma exploração em
512 qubits. Em 256 qubits, a entropia média de meia cadeia caiu
de 55,78 bits a 6% de medição para 6,53 bits a 16%. O cruzamento
de I₃ e os ajustes em escala finita localizam a vizinhança de 16%.
As janelas de taxa e profundidade deslocam o expoente ajustado.

[Relatório experimental](docs/resultados.md) ·
[Dados e esquema](dados/README.md) ·
[Figura em PDF](dados/figura.pdf)

## Laboratório

[Abra o laboratório no navegador](https://luisplacco.github.io/emaranhamento-monitorado/).
A página mostra o calendário de medidas, a posição dos fios do corte mínimo
e a entropia de duas trajetórias que compartilham o calendário inteiro.
Em 24 qubits e 64 camadas, trocar só as portas dá 1 ou 7 bits de entropia final.
O corte geométrico fornece a mesma cota de 8 bits para os dois casos.

- [Método e bibliografia](docs/metodo.md)
- [Demonstração da cota e reconstrução das trajetórias](docs/corte.md)
- [O efeito de retirar uma medida](docs/intervencao.md)
- [Quanto tempo a referência permanece emaranhada](docs/referencia.md)
- [Diário com as decisões e validações de cada etapa](docs/diario.md)
- [Como reproduzir os experimentos](docs/HANDOFF.md)

Com Node.js 22 ou superior, `node web/build.mjs` monta
`dist/emaranhamento.html`, que também abre sem conexão. No Windows, o
atalho `ABRIR LABORATORIO.bat` monta e abre o arquivo.

## Testes

Use Python 3.12 ou mais recente. A dependência abaixo serve ao oráculo de
amplitudes complexas e à análise estatística. O simulador só usa a biblioteca
padrão.

```powershell
python -m pip install -r requirements-verificacao.txt
python -m unittest discover -s tests -v
```
