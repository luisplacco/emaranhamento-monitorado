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
