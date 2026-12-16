# Cruzamento de I₃ em 1.024 e 2.048 qubits

## Protocolo antes da coleta

O estudo até 32N encontrou 16,25% no par de 512 e 1.024 qubits.
A continuação compara 1.024 com 2.048 qubits de acordo com o
mesmo modelo de portas Clifford e medidas locais em Z. Registra
I₃ e a entropia de meia cadeia em 16N, 32N e 64N. No anel maior,
os marcos são 32.768, 65.536 e 131.072 camadas.

A grade avança em passos de 0,25 ponto percentual. Em cada
tamanho, as taxas de 15,75%, 16,00% e 16,25% têm 64 trajetórias
cada. As duas pontas de 15,50% e 16,50% têm 16 trajetórias cada.
São 448 trajetórias, 224 por tamanho. Em 1.024 qubits, as chaves
em comum com a coleta anterior fornecem 80 leituras para
conferência em cada um dos marcos de 16N e 32N.

A diferença de I₃ entre os anéis é calculada em cada taxa. A
interpolação procura a passagem descendente na faixa de 15,50%
a 16,50%, com o mesmo critério de raízes ambíguas do
[ensaio de 32N](ensaio-32n.md#protocolo-antes-da-coleta).
Em 4.000 réplicas de bootstrap, reamostro cada condição
(tamanho e taxa) com sua própria contagem e seguro juntas as
três leituras de cada trajetória.

Relato os cruzamentos das médias, a frequência de réplicas
com uma raiz única e os intervalos condicionais a essa
identificação. Para a mudança de 32N a 64N, uso as réplicas
em que a raiz foi única nos dois tempos. As diferenças de
I₃ em cada taxa permitem avaliar as margens dos sinais.
A janela estreita e os tamanhos finitos definem o alcance
da estimativa.

- [Plano em JSON](../experimentos/plano_64n.json)
- [Resultados até 32N](ensaio-32n.md)
