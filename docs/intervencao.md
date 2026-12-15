# Retirar uma medida pode baixar a entropia final

No calendário de 24 qubits e p=16%, há 248 medidas antes da última
camada. Usei 16 sementes de portas novas. Para cada semente, comparei
a entropia final de meia cadeia com a do circuito após retirar cada
uma das 248 medidas. Todas as demais portas e posições de medida
ficaram fixas. A última camada foi a mesma em todos os casos.

| Mudança após retirar a medida (bits) | Pares |
| ---: | ---: |
| −1 | 196 |
| 0 | 3.538 |
| +1 | 234 |

Esses 3.968 pares compartilham o calendário e as 16 realizações de
portas. As contagens descrevem o conjunto enumerado e carregam essa
dependência. Cada linha dos dados identifica uma medida retirada e
armazena os deltas das mesmas 16 sementes.

Na semente `216943408240351032722645042941429240709`, retire a
medição do qubit 3 na primeira camada. A entropia final cai de
**4 para 3 bits**. Já na semente
`146390306489408749569303627306210435975`, retirar a medição do
qubit 14 na primeira camada faz a entropia subir de 4 para 5 bits.
O corte geométrico continua dando 8 bits nos dois exemplos.
Entre as 248 remoções, a cota ficou em 8 bits para 246 e subiu a 9
para duas. Restaurar um fio aumenta sua capacidade, então nenhum
corte do grafo pode ficar mais barato.

A medida é local no instante da projeção. O experimento compara
a entropia depois das camadas seguintes, que incluem portas
atravessando a fronteira entre a meia cadeia e seu complemento.

## A diferença cabe em um bit

Represente duas trajetórias estabilizadoras puras por seus subespaços
binários sem fases, L e M, ambos de dimensão N. Cada projeção usa
um desfecho físico possível na respectiva trajetória. Logo depois da edição,
elas têm N−1 geradores independentes em comum ou coincidem. Isso
ocorre porque medir um Pauli P conserva a parte do subespaço que
comuta com P e pode substituir um gerador por P.

Denote por K a interseção de L e M. Uma porta Clifford comum aplica
um mapa invertível aos dois e preserva a dimensão de K. Uma medição
comum de P preserva em ambos o espaço dos geradores de K que comutam
com P e inclui P. Se P já pertence a K, todo K é conservado. Caso
contrário, a restrição de comutação remove no máximo uma dimensão e
acrescentar P devolve uma dimensão. A interseção segue com dimensão
ao menos N−1 a cada etapa.

Ao projetar os geradores sobre a região A, cada subespaço pode
adicionar no máximo uma dimensão ao posto da projeção de K. Portanto,
os dois postos diferem no máximo por um. A fórmula S(A)=posto(A)−|A|
propaga a mesma cota para as entropias. O ensaio verifica a cota
em todos os pares e encontra exemplos que a atingem nos dois sentidos.

- [Sementes, remoções e resultados por par](../dados/intervencoes.json)
- [Explicação do corte geométrico](corte.md)
