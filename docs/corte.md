# Mesmas medidas, emaranhamento diferente

## Um corte separa os dois lados

Vemos o circuito como uma rede de tensores. As portas de dois qubits
são vértices, e cada fio que leva um qubit de uma porta até a próxima
é uma aresta. Um fio sem medida tem dimensão dois e custa um bit.
Uma projeção local em Z condicionada ao resultado tem posto um.
Ela pode ser escrita como produto de um vetor e um covetor, reduzindo
a dimensão daquele fio a um. Seu custo em bits é zero. A entrada
em |0⟩ também tem dimensão um.

Para separar as saídas de A e de seu complemento, contraia toda a
rede em cada lado do corte. Cada fio cortado de dimensão dois
introduz um índice de tamanho dois na soma entre os lados.
Com k fios desse tipo, a representação resultante tem posto de
Schmidt de no máximo 2^k. Como a entropia é limitada pelo logaritmo
desse posto, S(A) ≤ k. Podemos tomar o menor k dentre todos os cortes
do grafo.

A implementação resolve esse corte por caminhos aumentantes.
Um máximo de fluxo deixa um conjunto de vértices alcançáveis a
partir da fonte. Os fios originais que cruzam a fronteira são a
testemunha do corte.

## Uma testemunha concreta

Para cada um dos três calendários publicados, mantive os locais de
medida iguais e rodei 96 sequências diferentes de portas, usando as
mesmas condições de circuito. Em 24 qubits, com p=16% e 64 camadas,
a meia cadeia terminou entre **1 e 7 bits** entre os casos observados.
O corte de menor custo nessa geometria é **8 bits**. O corte fornece
uma cota; as portas concretas decidem o valor que o circuito atinge.

Os dois exemplos do navegador foram escolhidos como os extremos
entre os 96 candidatos. Essa seleção ilustra a diferença dentro
de uma geometria fixada. A varredura separada usa trajetórias
independentes para estimar médias.

- [Calendários, testemunhas do corte e sementes](../dados/testemunhas.json)
- [Skinner, Ruhman e Nahum, *Measurement-Induced Phase Transitions in the Dynamics of Entanglement*](https://arxiv.org/abs/1808.05953)
