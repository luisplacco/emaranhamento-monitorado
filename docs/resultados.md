# Resultados do anel monitorado

A varredura principal cobre 11 taxas de medição e sete tamanhos
de 16 a 256 qubits. São 11.484 trajetórias principais, 152
controles e 32 trajetórias exploratórias em 512 qubits. Cada
trajetória tem leituras em 2N e 4N camadas. O conjunto completo
aplica 344.733.696 portas de dois qubits.

[Figura em PDF](../dados/figura.pdf) ·
[Laboratório online](https://luisplacco.github.io/emaranhamento-monitorado/) ·
[Dados e esquema de arquivos](../dados/README.md)

## Entropia de meia cadeia

A tabela mostra a média em 4N e o intervalo de bootstrap de
95% em bits. Cada ponto combina trajetórias independentes na
mesma taxa e tamanho.

| Qubits | Medição a 6% | Medição a 16% | Medição a 20% |
| ---: | ---: | ---: | ---: |
| 16 | 5,04 [4,89 a 5,19] | 2,29 [2,12 a 2,46] | 1,78 [1,62 a 1,94] |
| 64 | 16,77 [16,49 a 17,05] | 4,68 [4,44 a 4,92] | 2,47 [2,29 a 2,66] |
| 128 | 30,21 [29,85 a 30,56] | 5,50 [5,22 a 5,80] | 2,51 [2,32 a 2,71] |
| 256 | 55,78 [55,11 a 56,45] | 6,53 [6,10 a 6,98] | 2,53 [2,27 a 2,80] |

A média cresce com o tamanho bem mais depressa a 6% do que a
20%. No controle de 256 qubits sem medidas, a média foi de
127,42 bits, perto do máximo de 128 bits. Em todos os controles
com p=100%, a entropia e I₃ deram zero nas duas profundidades.

Para N=256 e p=16%, a diferença pareada na entropia entre 4N e
2N foi −0,10 bit, com intervalo de [−0,69 a 0,52]. A mesma
diferença para I₃ foi 0,02 bit [−0,19 a 0,24]. Os intervalos
quantificam o que a janela observada consegue distinguir perto
do cruzamento.

## Onde as curvas de I₃ se encontram

Interpolei as médias linearmente entre taxas publicadas e usei
a janela de 12% a 20%. Cada réplica reamostra as trajetórias
dentro de cada condição e refaz a interpolação.

| Qubits comparados | Raízes das médias | Réplicas com uma única raiz |
| --- | --- | ---: |
| 32 e 64 | 15,84% | 77,46% |
| 64 e 128 | 15,78% | 66,38% |
| 128 e 256 | 15,95% e 20,00% | 0,125% |

Para o último par, todas as trajetórias nas duas condições de
20% deram I₃ igual a zero em 4N. A igualdade na borda aparece em
todas as réplicas. As três réplicas com uma única raiz guardam
somente essa igualdade. Os cruzamentos internos colocam a
mudança de comportamento perto de 16% nesta faixa de tamanhos.

## Sensibilidade à janela e à profundidade

O ajuste de escala finita busca uma curva comum de I₃
na vizinhança do cruzamento. O parâmetro p★ centraliza o eixo
de taxas efetivas. O parâmetro ν controla como esse eixo dilata
com N. A última coluna dá a raiz da média do quadrado dos
resíduos padronizados. [Método do ajuste](colapso.md)

| Ajuste | p★ | ν | Resíduo padronizado |
| --- | ---: | ---: | ---: |
| 4N, taxas de 14% a 18% | 15,975% | 1,225 | 0,88 |
| 2N, mesmas taxas | 15,900% | 1,375 | 0,64 |
| 4N, taxas de 12% a 20% | 16,300% | 1,600 | 1,27 |
| 4N, sem o tamanho de 32 qubits | 15,900% | 1,250 | 0,77 |
| 4N, com correção proporcional a 128/N | 15,725% | 1,075 | 0,83 |

O ajuste sem N=256 obteve p★ de 16,10% e ν de 1,20. A raiz do
erro quadrático médio padronizado foi de 1,63 nos cinco pontos
de 256 qubits reservados. Em 16%, a previsão de I₃
foi −0,53 bit e a amostra deu −0,32. Em 18%, a previsão foi
−0,14 e a amostra deu zero. O valor de ν variou de 1,075 a
1,600 sob mudanças de janela, profundidade e correção. Essa
sensibilidade limita a precisão do expoente que a coleta suporta.

## Exploração em 512 qubits

Cada uma das quatro taxas tem oito trajetórias e chega a 2.048
camadas. Os intervalos descrevem a amostra pequena dessa exploração.

| Taxa por qubit | Entropia média de meia cadeia em 4N (bits) |
| ---: | ---: |
| 8% | 77,75 [74,87 a 80,50] |
| 15% | 15,25 [13,25 a 16,88] |
| 17% | 4,625 [3,50 a 5,62] |
| 24% | 1,50 [0,75 a 2,38] |

O ajuste do expoente usa os dados da varredura principal, que
tem mais trajetórias por taxa e uma grade comum aos tamanhos.

## Controles e experimentos pareados

Dois circuitos com a mesma geometria de medidas terminaram com
1 e 7 bits, sob a mesma cota geométrica de 8 bits. Com as portas
fixas, retirar um ponto de medição causou diminuição de um bit
em 196 dos 3.968 pares examinados. Esses pares compartilham um
calendário e 16 sementes de portas. Em uma terceira experiência,
o bit quântico de referência permaneceu emaranhado até 4N em
64 de 64 trajetórias a 8%, e em zero de 64 a 24%, em 256 qubits.

- [Cortes e testemunhas](corte.md)
- [Remoções de uma única medida](intervencao.md)
- [Purificação e tempos censurados](referencia.md)
