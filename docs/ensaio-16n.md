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
