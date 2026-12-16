# O cruzamento de I₃ depois de 16N camadas

## Plano registrado antes da nova coleta

A primeira varredura observou o anel por 4N camadas. O novo
experimento acompanha três tamanhos, 128, 256 e 512 qubits, até
16N. Em 512 qubits, a última leitura ocorre após 8.192 camadas.
A primeira etapa tinha oito trajetórias por ponto de 512 qubits
e só duas taxas na faixa de 15% a 17%.

A amostragem agora usa 48 trajetórias por combinação de tamanho
e taxa para p de 14%, 15%, 15,5%, 16%, 16,5%, 17% e 18%. São
1.008 trajetórias. Leio S(AB) e I₃ da mesma trajetória em 4N, 8N
e 16N. Cada camada usa o mesmo modelo de portas Clifford e
medições em Z da coleta anterior.

A chave da trajetória mantém a semente mestra, o tamanho, a
taxa e o índice da primeira varredura. Assim, as 496 chaves
em comum permitem conferir S(AB), I₃ e a contagem de medidas
na leitura de 4N. Essas leituras sobrepostas são a mesma
amostra e entram uma única vez na análise.

## Como ler o cruzamento

O par principal compara 256 com 512 qubits. O par 128 com 256
é uma referência para avaliar a dependência do tamanho.
Na janela de 15% a 17%, faço a diferença I₃ do menor anel
menos I₃ do maior. A raiz candidata é uma passagem de positivo
para negativo por interpolação linear. Uma igualdade isolada
no interior só conta se estiver cercada por sinais opostos na
direção esperada. Platôs e igualdades na borda ficam explícitos.

Uso 4.000 réplicas de bootstrap. Cada réplica reamostra
trajetórias dentro de cada condição, preservando juntas as
três leituras temporais. Relato todas as raízes das médias, a
fração de réplicas com raiz única e a fração com raiz única
entre 15,5% e 16,5%. Reporto também a mudança da raiz entre
4N e 16N nas réplicas em que ambas são únicas.

A vizinhança de 16% corresponde a 15,5%–16,5%. Para avaliar
estabilidade com resolução de meio ponto percentual, uso o
intervalo da mudança pareada e a frequência de réplicas com
uma raiz nessa vizinhança. O intervalo é condicional às
réplicas com duas raízes identificáveis. As curvas completas
servem para interpretar casos ambíguos.

- [Plano em JSON](../experimentos/plano_16n.json)
- [Relatório a 4N](resultados.md)
- [Zabalo et al., cruzamento de informação mútua tripartida](https://arxiv.org/abs/1911.00008)

## Resultados

A coleta levou 10 min 35 s com dois processos e completou todas
as 1.008 trajetórias. As 336 trajetórias de 512 qubits chegaram
a 8.192 camadas. As 496 leituras compartilhadas com a primeira
varredura coincidiram em S(AB), I₃ e nos dois contadores de
medição em 4N.

### Comparação entre 256 e 512 qubits

| Profundidade | Passagens nas curvas médias | Réplicas com raiz única | Réplicas com raiz única entre 15,5% e 16,5% |
| --- | --- | ---: | ---: |
| 4N | 16,17% descendente e 16,93% ascendente | 33,65% | 32,13% |
| 8N | 15,95% descendente | 90,78% | 86,68% |
| 16N | **15,99% descendente** | **99,90%** | **99,88%** |

Em 16N, o intervalo de bootstrap de 95% para a raiz única
foi de **15,89% a 16,29%**. O intervalo usa as réplicas nas quais
a passagem foi identificada de forma única. Em 8N, ficou entre
15,65% e 16,63%. A raiz das médias mudou 0,04 ponto percentual
de 8N para 16N. Na comparação pareada, 90,73% das réplicas
tiveram uma raiz em ambos os tempos. Nelas, a mediana do
deslocamento foi +0,04 ponto percentual e o intervalo de 95%
foi de −0,60 a +0,47 ponto percentual.

A vizinhança de 16% se manteve no ensaio prolongado. O intervalo
do deslocamento ainda alcança −0,60 ponto percentual. Isso limita
a conclusão de estabilidade dentro de meio ponto percentual.
Para 4N e 16N, apenas 33,63% das réplicas tiveram uma raiz única
em ambos os tempos, o que torna essa comparação mais dependente
da seleção de raízes.

Perto do cruzamento, o tempo extra também mudou o próprio I₃.
Em 512 qubits a p=15,5%, a média de I₃ passou de −1,19 bit
em 4N para −2,40 bits em 16N. O intervalo da mudança pareada
foi de −1,83 a −0,58 bit. Em p=16%, a média foi −0,354 bit
nos dois tempos, com intervalo de −0,27 a +0,27 bit para a
mudança. São dois contrastes descritivos e locais.

### Comparação entre 128 e 256 qubits

O cruzamento descendente das médias em 16N foi de 16,20%.
A raiz foi única em 82,35% das réplicas. O intervalo condicional
foi de 15,81% a 16,81%. Entre 4N, 8N e 16N, os cruzamentos
descendentes das médias foram 15,81%, 16,17% e 16,20%. Em 8N,
houve também uma passagem ascendente perto de 16,90%.

Os valores se referem a profundidades e tamanhos finitos. A
interpolação usa taxas separadas por 0,5 ponto percentual nas
proximidades do cruzamento. Os intervalos de bootstrap medem
o erro amostral e não incluem possíveis efeitos de curvatura
entre as taxas nem ajustes por múltiplos contrastes.

- [Figura em PDF](../dados/figura-16n.pdf)
- [Dados por trajetória](../dados/trajetorias-16n.csv)
- [Resumo das réplicas e cruzamentos](../dados/resumo-16n.json)
- [Comandos para reproduzir](HANDOFF.md#continuação-até-16n)
