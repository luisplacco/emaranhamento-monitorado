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
