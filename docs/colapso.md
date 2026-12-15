# Como verificar um colapso de I₃

Os cruzamentos obtidos pela interpolação entre pares de tamanhos
podem oscilar. Como segunda leitura, ajusto uma curva comum à
vizinhança do cruzamento. Para cada N e p, uso a média de I₃ depois
de 2N ou 4N camadas. Ajusto os tempos separadamente.

Escolho a coordenada u = 100(p−p★)(N/128)^(1/ν). O limiar p★
centraliza o eixo e ν regula quanto cada tamanho dilata o eixo.
Em cada par (p★, ν) da grade, mínimos quadrados ajustam um
polinômio cúbico em u. A versão com correção soma um termo
proporcional a 128/N. O escore é a raiz da média dos resíduos
quadráticos divididos pelo erro de cada média.

Para uma condição com m trajetórias e variância amostral s²,
uso √((s²+0,25)/m) como escala de resíduo. O piso de 0,25 bits²
mantém peso finito em condições que apresentaram o mesmo I₃ em
todas as trajetórias. A grade é discreta. O escore serve para
diagnosticar o ajuste e a sensibilidade. A profundidade, a janela
de taxas e a correção de tamanho podem deslocar os parâmetros.

O teste de previsão retém todas as condições de N=256. Os
parâmetros são ajustados nos anéis de 32, 64, 96, 128 e 192 qubits.
Os cinco pontos de N=256 são comparados depois, sem recalibrar
o polinômio. Um erro alto nesse teste expõe a dificuldade de
estender o colapso para tamanhos maiores.

- [Plano registrado no diário](diario.md#14--plano-de-diagnóstico-por-colapso)
- [Zabalo et al., *Critical properties of the measurement-induced transition in random quantum circuits*](https://arxiv.org/abs/1911.00008)
