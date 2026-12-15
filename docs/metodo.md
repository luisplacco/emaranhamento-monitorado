# Como o circuito é simulado

## Ensaio

N qubits iniciam em |0⟩ e ocupam um anel. Em camadas pares, as portas
atuam em (0,1), (2,3) e assim por diante. Nas ímpares, começa em (1,2)
e termina com a ligação (N−1,0). Cada ligação sorteia uma ação
simplética Clifford uniforme. Depois de cada camada, cada qubit é
medido em Z com probabilidade p, independentemente dos demais.
O cálculo é para trajetórias condicionadas aos resultados das
medições. A localização de uma medida é um sorteio independente da
porta e das demais localizações.

## Representação binária

Uma cadeia de Paulis tem vetores binários x e z. Os pares (0,0),
(1,0), (0,1) e (1,1) representam I, X, Z e Y. O produto vira XOR
quando ignoramos a fase. O produto simplético x·z′ + z·x′, módulo 2,
diz se duas cadeias anticomutam. Clifford transforma esses vetores
linearmente e preserva o produto simplético. Em dois qubits
existem 720 mapas simpléticos. Escolher um mapa uniforme equivale
a escolher a ação de uma Clifford uniforme sobre os Paulis sem fase.

A tabela guarda duas colunas por qubit. Cada bit de uma coluna
corresponde a um gerador estabilizador. Para medir Z no qubit q,
a coluna Xq lista os geradores que anticomutam com o observável.
Se estiver vazia, a medida é determinística. Caso contrário,
escolhemos um gerador dessa lista e multiplicamos os demais
anticomutantes por ele. O gerador escolhido é substituído por Zq.
O sinal do substituto depende do resultado da medida; o subespaço
binário gerado é o mesmo nos dois resultados possíveis. As
entropias e o caráter aleatório ou determinístico de cada medida
podem ser propagados sem carregar o sinal.

## Entropias

Seja r_A o posto das colunas de X e Z restritas aos qubits de A.
O núcleo dessa projeção contém N−r_A geradores independentes que
agem apenas fora de A. Para o complemento B, a entropia
estabilizadora é |B|−(N−r_A). Como a trajetória é pura, S(A)=S(B),
então S(A)=r_A−|A|. Usamos eliminação gaussiana sobre GF(2) e
reportamos a entropia em bits.

Dividimos o anel em quatro regiões consecutivas A, B, C e D, de
mesmo tamanho. Usamos S(AB) para a meia cadeia e

```text
I₃ = S(A) + S(B) + S(C) + S(D) − S(AB) − S(AC) − S(BC)
```

como diagnóstico. A expressão substitui S(ABC) por S(D) usando a
pureza do anel. Os valores em 2N e 4N camadas são da mesma trajetória.
Para calcular a incerteza, a unidade independente é a trajetória,
e a comparação entre tempos deve preservar o pareamento.

## Conferência independente

O oráculo denso de teste aplica as portas elementares diretamente às
amplitudes complexas. Ele sorteia cada resultado de medida pela
regra de Born, normaliza o vetor projetado e calcula S pelos
valores singulares da matriz bipartida. A auditoria compara 11.040
entropias de estados entre quatro e oito qubits e verifica quais
projeções têm resultado aleatório. Um anel de 512 qubits exigiria
2^512 amplitudes pelo cálculo direto.

## Controle analítico de dois qubits

Um estado estabilizador puro de dois qubits, sem os sinais, é
especificado por um subespaço isotrópico de dimensão dois em quatro
coordenadas binárias. Há 15 subespaços. Para contar, escolha um dos 15
vetores não nulos, depois um dos seis vetores independentes que
comutam com ele. Cada subespaço contém seis bases ordenadas.

Nove subespaços são produto, um para cada par de eixos locais de
Pauli em {X, Y, Z}. Cada um dos outros seis tem um bit de entropia
de emaranhamento. O grupo simplético age transitivamente sobre os
subespaços, de modo que cada um aparece 48 vezes entre as 720 portas
aplicadas a |00⟩. O teste exaustivo recupera as 288 saídas emaranhadas.

Uma medição projetiva local deixa um estado produto nesse par.
Se cada qubit é medido de forma independente com probabilidade p
logo depois da porta, a entropia média exata do primeiro é
(2/5)(1 − p)² bits. O teste enumera as quatro máscaras de medida.

## Referências

- [Aaronson e Gottesman, *Improved Simulation of Stabilizer Circuits*](https://doi.org/10.1103/PhysRevA.70.052328).
- [Fattal et al., *Entanglement in the Stabilizer Formalism*](https://arxiv.org/abs/quant-ph/0406168).
- [Li, Chen e Fisher, *Measurement-driven entanglement transition in hybrid quantum circuits*](https://arxiv.org/abs/1901.08092).
