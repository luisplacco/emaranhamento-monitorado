# Diário do experimento

## 01 · Álgebra local

Comecei pelo grupo simplético de dois qubits. A busca em largura gera
cada mapa uma vez e guarda uma sequência de portas H, S e CNOT que o
realiza. Os testes conferem 720 mapas, que cada mapa permuta os 16
Paulis sem fase e que todo mapa preserva a comutação dos geradores.

A tabela guarda um bit por gerador em cada coluna. A primeira
verificação de ponta a ponta prepara um par de Bell e mede um qubit
em Z. As entropias passam de um bit para zero e a segunda medição é
determinística. A próxima etapa é repetir circuitos aleatórios com
um segundo método, a evolução direta de amplitudes.

## 02 · Oráculo denso

Implementei separadamente H, S, CNOT e a projeção em Z em um vetor de
amplitudes complexas. Cada Clifford sorteado é desdobrado na sua
sequência de portas. Para cadeias de 4, 6 e 8 qubits, comparei a
aleatoriedade de cada medida e a entropia, via valores singulares,
das partições de um qubit e de metade da cadeia.

O teste compreende 32 trajetórias, em 12 camadas, com três taxas de
medição. As duas representações concordaram. Foi possível então
usar a tabela sem fases para medir tanto a entropia de meia cadeia
quanto I₃, que envolve quatro quartos do anel.

## 03 · Plano e retomada

Fixei as taxas e tamanhos no plano antes de consultar a varredura.
A etapa principal cobre 11 taxas e sete tamanhos entre 16 e 256.
Os controles usam p=0 e p=1. Uma etapa exploratória de apenas oito
trajetórias por taxa chega a 512 qubits.

Anoto as entropias depois de 2N e 4N camadas, dentro da mesma
trajetória, para avaliar o efeito do tempo de evolução. Os fluxos
aleatórios de porta e de medida são separados. O identificador
de cada trajetória inclui a semente, o tamanho, a taxa e o índice.
O SQLite conserva as chaves concluídas, inclusive após interrupção.
Testei que repetir uma chave reproduz a trajetória e que o banco
registra uma única linha quando recebe a mesma chave duas vezes.
