# Dados reproduzíveis

## Continuação até 32N

[trajetorias-32n.csv](trajetorias-32n.csv) guarda 480 trajetórias
de 512 e 1.024 qubits. A chave usa `n,p_ppm,trajetoria`.
Os blocos de observáveis e contadores têm sufixos `_8n`,
`_16n` e `_32n`. Cada contador soma os eventos ocorridos
desde o início da trajetória até a leitura correspondente.

[resumo-32n.json](resumo-32n.json) contém as curvas, as raízes
e seus diagnósticos. Divida as posições ou deslocamentos
em ppm por 10.000 para obter porcentagens ou pontos
percentuais. As somas dos arquivos estão em
[SHA256SUMS-32n](SHA256SUMS-32n).
[Protocolo e resultados](../docs/ensaio-32n.md)

## Continuação até 16N

[trajetorias-16n.csv](trajetorias-16n.csv) guarda as 1.008
trajetórias dos anéis de 128, 256 e 512 qubits. Depois da
chave `n,p_ppm,trajetoria`, cada bloco tem `s`, `i3`,
`medidas` e `aleatorias`, com sufixo `_4n`, `_8n` ou
`_16n`. Os contadores são cumulativos. As três leituras
da mesma linha compartilham a trajetória.

[resumo-16n.json](resumo-16n.json) contém a análise por condição,
as diferenças de I₃ entre os pares e a fração de raízes válidas
nas réplicas de bootstrap. As posições das raízes e os
deslocamentos ficam em ppm. Divida por 10.000 para obter
porcentagem ou pontos percentuais, respectivamente.
Os hashes ficam em [SHA256SUMS-16n](SHA256SUMS-16n).
[Protocolo e resultados](../docs/ensaio-16n.md)

## Coleta inicial até 4N

O plano da varredura está em [experimentos/plano.json](../experimentos/plano.json).
A semente mestra é 20261215. Os índices de trajetória começam em zero.
As taxas de medição aparecem em partes por milhão (`p_ppm`). Por exemplo,
160000 significa que cada qubit tem probabilidade de 16% de ser medido em
uma camada. A entropia usa logaritmo na base dois.

## Trajetórias

[trajetorias.csv](trajetorias.csv) contém uma linha por trajetória.

| Campo | Significado |
| --- | --- |
| `grupo` | Varredura principal, controles de p=0 e p=1, ou exploração em 512 qubits |
| `n`, `p_ppm`, `trajetoria` | Tamanho do anel, taxa e índice dentro da condição |
| `s_2n`, `s_4n` | Entropia de meia cadeia depois de 2N e 4N camadas |
| `i3_2n`, `i3_4n` | Informação mútua tripartida nos mesmos instantes |
| `medidas`, `aleatorias` | Totais de projeções em 4N camadas e de resultados fisicamente aleatórios |

São 11.484 trajetórias principais de 16 a 256 qubits, 152 controles
e 32 trajetórias exploratórias em 512 qubits. As duas leituras temporais
de uma linha pertencem ao mesmo circuito até 2N. Os intervalos de
mudança usam a diferença dentro de cada linha.

## Memória de um qubit externo

[referencia.csv](referencia.csv) tem 3.456 trajetórias. Além de `n`,
`p_ppm` e `trajetoria`, guarda a `primeira_purificacao`, em camadas
desde o fim do preparo, o indicador `censurada` e o `limite` de 4N.
Quando `censurada=1`, `primeira_purificacao` grava o fim da janela
observada. A purificação em 4N, quando observada, usa `censurada=0`.

## Inspeção de um calendário

[testemunhas.json](testemunhas.json) conserva a máscara binária de
medidas de cada camada, as entropias extremas, o histórico das cotas e
os fios do corte mínimo final. O bit q da máscara marca o qubit q.
Os fios usam pares [camada, qubit] com índices a partir de zero.
Entropias por camada usam a ordem de execução. As sementes em decimal
são strings para guardar os inteiros de 128 bits sem arredondamento.

[intervencoes.json](intervencoes.json) contém 16 sementes independentes
de portas, cada uma avaliada com o calendário original e com todas as
remoções individuais elegíveis. A chave de cada remoção é o par
`camada` (a partir de 1) e `qubit` (a partir de 0). A posição de cada
delta corresponde à mesma posição em `sementes_portas` e `s_original`.
Um delta positivo significa que retirar a medida aumentou a entropia.
As contagens somam os pares examinados nesse calendário.

## Resumo

[resumo.json](resumo.json) agrega o CSV principal e os experimentos de
referência. Em cada condição da varredura, a tripla estatística contém
média e limites percentis de bootstrap de 95%, nessa ordem. As curvas
da referência usam 17 pontos igualmente espaçados de 0 a 4N.
Os cruzamentos guardam todas as raízes centrais isoladas na janela
de 12% a 20%, a fração de réplicas com uma raiz e, se houver, o intervalo
condicional a essa fração. Um platô de raízes é representado por `null`.

[colapso.json](colapso.json) guarda os ajustes do polinômio de
escala finita e a previsão para as cinco condições reservadas
de 256 qubits. [figura.pdf](figura.pdf) reúne os gráficos das
entropias, da diferença pareada e da referência. O arquivo
[SHA256SUMS](SHA256SUMS) identifica as cópias publicadas.

- [Como reconstruir os arquivos](../docs/HANDOFF.md)
- [Método e observáveis](../docs/metodo.md)
