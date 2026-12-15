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
