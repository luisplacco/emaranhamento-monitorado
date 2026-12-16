# O cruzamento de I₃ em 512 e 1.024 qubits

## Protocolo antes da coleta

A varredura de 16N encontrou o cruzamento em 15,99% entre
256 e 512 qubits. A continuação compara 512 com 1.024 qubits
em 8N, 16N e 32N. No anel maior, as três leituras ocorrem em
8.192, 16.384 e 32.768 camadas.

Uso as cinco taxas entre 15% e 17%, em passos de meio ponto
percentual, e 48 trajetórias por condição. São 480 trajetórias,
240 por tamanho. O protocolo preserva o circuito em anel, as
portas Clifford e as medidas locais em Z. Também preserva as
sementes das 240 trajetórias de 512 qubits já publicadas. Assim,
as leituras em 8N e 16N fornecem 480 pontos de conferência.
Cada trajetória entra uma única vez na análise.

A diferença I₃(512) menos I₃(1.024) fornece o cruzamento. Uma
passagem descendente na janela de 15% a 17% é candidata.
O critério de raiz única e o tratamento de empates, bordas e
platôs seguem o [protocolo de 16N](ensaio-16n.md#como-ler-o-cruzamento).
Reamostro 4.000 vezes, mantendo as três leituras de cada
trajetória juntas. Reporto o cruzamento das médias, a fração de
réplicas com raiz única e a fração com raiz única entre 15,5%
e 16,5%. O intervalo da mudança de 16N para 32N é calculado
nas réplicas com raiz única nos dois tempos.

A faixa de 15,5% a 16,5% define a vizinhança de 16%. Para
avaliar estabilidade dentro de meio ponto percentual, uso
os limites do intervalo pareado da mudança. Também calculo
as diferenças de I₃ nos pontos vizinhos. Isso permite ver
mudanças no observável mesmo se o cruzamento continuar na
mesma região.

- [Plano de coleta](../experimentos/plano_32n.json)
- [Varredura anterior](ensaio-16n.md)

## Resultados

A execução completou as 480 trajetórias em 38 min 08 s, com dois
processos. Cada tamanho teve 240 trajetórias e o motor aplicou
5.033.164.800 portas de dois qubits. As 480 leituras em comum
com a coleta anterior coincidiram nos observáveis e nos
contadores de medição.

| Profundidade | Cruzamento descendente das médias | Réplicas com raiz única | Réplicas com raiz única entre 15,5% e 16,5% |
| --- | --- | ---: | ---: |
| 8N | 16,42% | 58,35% | 58,35% |
| 16N | Empate entre 16,5% e 17% na interpolação | 31,25% | 28,98% |
| 32N | **16,25%** | **69,38%** | **60,28%** |

Em 8N houve também uma igualdade na borda de 17%. Em 16N,
as diferenças médias foram zero em 16,5% e 17%. A interpolação
dessas duas taxas forma um platô. Em 32N, o cruzamento estimado
ficou na vizinhança de 16%. Entre as réplicas com raiz única, os
percentis de 2,5% e 97,5% foram **15,94% e 16,83%**. O intervalo
alcança taxas acima da faixa de 15,5% a 16,5% definida no plano.

A comparação de 16N com 32N reteve **869 das 4.000 réplicas**
(21,73%), nas quais havia uma raiz única em cada tempo. A
mediana da mudança foi de +0,03 ponto percentual. Os percentis
de 2,5% e 97,5% da mudança foram de −0,50 a +0,99 ponto
percentual. A seleção de raízes e o limite superior deixam
em aberto a estabilidade dentro de meio ponto percentual.

### Diferenças de I₃ em 32N

| Probabilidade de medição | I₃(512) menos I₃(1.024), em bits | Intervalo de bootstrap de 95% |
| ---: | ---: | ---: |
| 15,5% | +1,69 | +0,98 a +2,40 |
| 16,0% | +0,02 | −0,25 a +0,29 |
| 16,5% | −0,02 | −0,13 a +0,06 |

A separação é clara em 15,5%. Em 16% e 16,5%, as diferenças
centrais ficam próximas de zero, e os dois intervalos incluem
zero. O cruzamento de 16,25% interpola valores medidos em
16% e 16,5%. O passo da grade limita a resolução sobre a
forma das curvas entre esses pontos.

- [Figura em PDF](../dados/figura-32n.pdf)
- [Dados por trajetória](../dados/trajetorias-32n.csv)
- [Resumo das réplicas](../dados/resumo-32n.json)
- [Como reproduzir](HANDOFF.md#continuação-até-32n)
