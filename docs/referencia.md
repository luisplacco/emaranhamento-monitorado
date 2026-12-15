# Quanto tempo um bit quântico fica escondido no anel?

Preparo um par de Bell entre o qubit 0 do anel e uma referência
externa R. O anel evolui por 2N camadas de portas sem medição
para espalhar a informação que compartilha com R. A referência
fica isolada. Depois do preparo, começa o relógio do experimento.

Em cada camada monitorada, calculo S(R). A entropia de um único
qubit estabilizador é zero ou um bit. Quando cai a zero, R se
separa do anel naquela trajetória e não volta a se emaranhar com
ele, porque as operações posteriores continuam agindo só no
anel. A primeira camada em que isso acontece é o tempo de
purificação. Se não acontece até 4N camadas, o tempo é censurado
à direita.

O CSV guarda cada trajetória e o indicador de censura. A página
mostra a fração em que R ainda está emaranhada em tempos de 0 a
4N. O valor no último tempo indica sobrevivência até a janela
observada, inclusive quando a trajetória teria purificado mais
tarde. A média restrita usa o mínimo entre a primeira purificação
e a janela de 4N.

Variamos N de 16 a 256 e usamos seis probabilidades de medição.
Cada trajetória usa uma semente independente, separada das
sementes da varredura de I₃. Esse ensaio parte de um único bit
emaranhado e tem um protocolo de preparo próprio.

[Dados por trajetória](../dados/referencia.csv) ·
[Gullans e Huse, *Dynamical Purification Phase Transition Induced by Quantum Measurements*](https://doi.org/10.1103/PhysRevX.10.041020)
