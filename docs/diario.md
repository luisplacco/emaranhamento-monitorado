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

## 04 · Cota geométrica

Modelei as portas como nós e os fios de dimensão dois como arestas
de custo um. Uma medida projetiva divide o fio em duas peças de
dimensão um. Testei o corte por fluxo contra todos os cortes de
uma rede curta e conferi que a entropia fica abaixo da cota nas
trajetórias de 4, 8 e 12 qubits.

Separei os sorteios para auditar o papel da geometria. No
calendário de p=16% e 64 camadas, as 96 sequências deram extremos
de 1 e 7 bits, apesar de o corte geométrico dar 8. Guardei
os locais das medidas, as duas sementes e os fios do corte.

## 05 · Memória quântica e incerteza

Acrescentei um qubit de referência emaranhado com o anel. As portas
atuam só no anel. Verifiquei os extremos: sem medidas, o bit de
emaranhamento dura até o fim da janela; com todas as medidas, ele
desaparece na primeira camada monitorada. O experimento registra
se o tempo de purificação foi observado ou censurado.

Implementei os intervalos com reamostragem das trajetórias
independentes. Para comparar 2N e 4N, calculei a diferença dentro
de cada trajetória antes da reamostragem. Um teste usa diferenças
iguais sob trajetórias distintas e recupera intervalo de largura
zero. O diagnóstico de cruzamento conserva raízes múltiplas,
ausência de raiz e platôs em vez de escolher a interseção mais
conveniente.

## 06 · Instrumento de leitura

Montei a página em HTML, CSS e JavaScript, com gráficos em Canvas
e tabelas para ler os números. O controle de camada move a seleção
no calendário e nas curvas ao mesmo tempo. O vermelho representa
os fios do corte final, mesmo quando outra camada está selecionada.
A tabela usa a cota da camada selecionada.

O empacotador inclui os dados no próprio HTML. Testei a
inicialização com as testemunhas sozinhas e com uma prévia da
varredura e da referência. Conferi a mudança de camada, a volta
para a última camada, a troca do observável e as tabelas.
A primeira publicação inclui as testemunhas completas. Os dados
da varredura entram após o fim da execução e a auditoria dos CSVs.

## 07 · Controles analíticos e dos arquivos

Enumerei os 720 mapas aplicados a |00⟩ para comparar a entropia com
um cálculo independente. A contagem dá 288 pares emaranhados.
Uma medida em qualquer um dos dois qubits zera a entropia. Isso
confere a expressão (2/5)(1 − p)² para uma camada de dois qubits.

Enrijeci a validação do CSV da referência. Uma linha deve ter
tamanho, taxa e índice esperados, e o índice só pode aparecer uma
vez em cada condição. Confirmei o caso de fronteira usando uma
purificação na última camada e uma trajetória censurada nessa
mesma camada. Ambas contribuem com 4N para o tempo restrito,
mas só a censurada permanece emaranhada no último instante.

## 08 · Plano para retirar uma medida

Escolhi antes da execução o calendário de 24 qubits e p=16% já
publicado, com 64 camadas. Para cada uma de 16 sementes novas de
portas vou repetir o circuito completo e retirar, uma por vez,
cada medida das primeiras 63 camadas. A última camada fica fixa
para que a intervenção tenha a mesma leitura terminal.

Para cada par vou registrar S(AB) sem aquela medida menos S(AB)
com o calendário original. A capacidade do corte mínimo é uma
segunda leitura. Restaurar um fio de dimensão dois só pode elevar
ou manter a cota, mesmo quando entropias de circuitos específicos
mudam em outra direção. A distribuição do ensaio é condicional
a um calendário. Para relatar casos concretos, preservo os pares
com os deltas extremos e desempato pela ordem de camada, qubit
e índice da semente.

## 09 · Efeito de uma medida intermediária

Os 3.968 pares deram 196 reduções de um bit, 3.538 empates e
234 aumentos de um bit depois de retirar uma medida. A geometria
continuou com cota de 8 bits em 246 remoções e subiu para 9
nas duas restantes. Uma trajetória caiu de 4 para 3 bits
após retirar a medida do qubit 3 na primeira camada.

A nova entrada de máscaras executa portas e medidas no mesmo
motor. Um teste reproduz coluna por coluna uma trajetória sorteada.
Regerei o JSON das testemunhas e conferi que ele permaneceu
idêntico byte a byte. Também demonstrei a cota de um bit por
interseção dos subespaços estabilizadores. Em cada par comparei a
entropia com seu corte e com o limite da alteração de uma medida.

## 10 · Navegação pelas intervenções

Incluí os dados de retirada de medidas no HTML. A página abre em
um exemplo de redução de 4 para 3 bits. Os dois seletores permitem
inspecionar as 248 medidas elegíveis e as 16 sequências de portas.
Adotei a disposição de qubits em linhas e tempo na horizontal
usada pelo Quirk. Para os intervalos da varredura, usei segmentos
verticais com marcas nas extremidades, como nos exemplos de Plot.

- [Manual do Quirk](https://github.com/Strilanc/Quirk/wiki/How-to-use-Quirk)
- [Marcas de intervalo no Observable Plot](https://observablehq.github.io/plot/marks/rule)

## 11 · Reprodução em Linux

O GitHub Actions roda a suíte em Linux com Python 3.14 e monta
o HTML com Node.js 24. A rotina regenera os calendários e os
cortes e compara o JSON produzido com o arquivo publicado.
Quando o resumo da varredura estiver no repositório, ela também
refaz a análise dos CSVs e compara o resultado byte a byte.

O primeiro acionamento encerrou antes de iniciar o runner. A
receita ficou disponível por execução manual. Os testes, a
regeneração de arquivos e a montagem foram conferidos localmente.

## 12 · Ensaio de memória completo

Conferi 3.456 índices, completos e únicos, no CSV de referência.
A reexportação do banco SQLite produziu o mesmo SHA-256. Em 256
qubits, os 64 ensaios de 8% conservaram o bit emaranhado até 4N.
Em 16%, foram 13 de 64. Em 24%, todos purificaram antes do fim
da janela. Publiquei o CSV e os controles de leitura dessa memória.

## 13 · Figura estática para conferir a análise

Montei quatro painéis a partir do JSON. O primeiro mostra a
entropia por qubit, o segundo abre a vizinhança do cruzamento de
I₃, o terceiro mostra a mudança pareada entre 2N e 4N, e o quarto
mostra a referência em 256 qubits. Os pontos da varredura levam
barras de bootstrap de 95%. As curvas de referência mostram a
fração observada a cada N/4 camadas.

Renderizei uma prévia antes da coleta completa para conferir
eixos, unidades, zero e legenda. O PDF final usa apenas o resumo
da coleta completa.

## 14 · Plano de diagnóstico por colapso

Os primeiros cruzamentos de I₃, até 128 qubits, indicaram uma
vizinhança de 16%. Antes de consultar a varredura de 256 qubits,
fixei um diagnóstico exploratório de escala finita. Um polinômio
cúbico aproxima a curva comum em função de
(p−p★)(N/128)^(1/ν). Uma grade cobre p★ de 14,4% a 17,4% em
passos de 0,025 ponto percentual, e ν de 0,70 a 2,20 em passos
de 0,025. A janela de taxas de entrada é de 14% a 18%.

Vou comparar 2N com 4N camadas, abrir a janela para 12% a 20%,
excluir o menor anel de 32 qubits e testar uma correção aditiva
proporcional a 128/N. Um ajuste adicional retém as medidas de
256 qubits para uma conferência fora da amostra. O escore é
descritivo. A estabilidade dos parâmetros e dos resíduos é
parte do resultado.

## 15 · Ajuste e validação sintética

Implementei mínimos quadrados ponderados para cada par da grade.
O erro padrão leva um piso de 0,25 bits² na variância estimada.
Com isso, as condições de variância amostral zero têm peso finito.
Usei um polinômio sintético com p★=15,95% e ν=1,30 para conferir
o algoritmo. O teste recuperou os dois parâmetros e o resíduo
numérico ficou abaixo de 10⁻¹⁰. A análise real separa os pontos
de N=256 reservados para o teste de previsão.

## 16 · Coleta e reprodução dos arquivos

A varredura terminou em cerca de 1h04 com dois processos de
simulação. O banco registrou 11.668 chaves únicas. A exportação
final e uma segunda exportação produziram o mesmo CSV byte a
byte. Confirmei a integridade dos dois bancos locais e a
presença dos controles em cada tamanho previsto.

Reexecutei seis trajetórias da varredura, incluindo uma de
512 qubits, e três da referência. Comparei os observáveis,
a contagem de medidas e a censura com os arquivos publicados.
Num plano curto, executei 4 trajetórias e retomei as 12 faltantes.
O CSV coincidiu com o da execução direta de todas as 16, que
usou um único processo. Refiz as duas análises estatísticas
e conferi que os JSONs ficaram idênticos em execuções repetidas.

## 17 · Relatório e publicação

O relatório põe lado a lado as taxas de 6%, 16% e 20%. Mostra
o cruzamento interno perto de 16% e situa o encontro adicional
em 20%, onde as duas amostras maiores deram I₃ igual a zero.
Inclui o teste com 256 qubits fora do ajuste, a sensibilidade
do expoente e as amostras exploratórias de 512 qubits.

Os 19 testes passaram. Conferi a figura renderizada e executei
o JavaScript do HTML final com controles e tabelas de teste,
incluindo as quatro condições de 512 qubits. A versão 1.0
publica o HTML autônomo, a figura e os hashes dos dados.

- [Relatório experimental](resultados.md)
- [Reconstrução da coleta e da página](HANDOFF.md)
- [Versão 1.0 para download](https://github.com/luisplacco/emaranhamento-monitorado/releases/tag/v1.0.0)

## 18 · Plano para observar até 16N

Fixei sete taxas e 48 trajetórias por condição, nos anéis de
128, 256 e 512 qubits. Reutilizo a chave aleatória anterior
onde existe sobreposição. O plano define as leituras pareadas
e como distinguir uma mudança de sinal de um encontro entre
curvas que já chegaram a zero.

- [Protocolo de 16N](ensaio-16n.md)

## 19 · Motor compilado e retomada

A evolução em C recebe os sorteios do Python. Ela representa
cada coluna estabilizadora em palavras de 64 bits e devolve
as colunas para a rotina de entropia já usada na varredura
anterior. No Windows, a biblioteca tem uma entrada mínima e
dispensa a biblioteca de execução da linguagem C.

Comparei todas as colunas e os contadores de medidas em oito
tamanhos de 4 a 512 qubits, duas sementes por tamanho, quatro
blocos com taxas distintas e alternância de paridade. Um teste
suplementar conferiu as três leituras completas em 32 qubits.
O coletor confirma cada trajetória concluída no SQLite para
que uma interrupção permita retomar pelas chaves que faltam.

## 20 · Raízes, ambiguidades e erro amostral

O analisador interpola a diferença de I₃ entre anéis. Ele guarda
passagens em ambas as direções, igualdades de borda, toques e
platôs. A raiz única usada nos intervalos exige uma passagem
descendente, sem inversão, toque ou platô na janela. Igualdades
na borda ficam disponíveis como diagnóstico. Nos intervalos do
deslocamento, a fração de réplicas retidas quantifica quanto a
seleção de raízes condiciona a leitura.

Um teste sintético usa três tempos idênticos por construção.
Em todas as réplicas retidas, a diferença da raiz é zero.
Outros testes cobrem interpolação, cruzamento que cai exatamente
na grade, platô e raiz adicional.

O PDF põe a diferença de I₃ em função de p para os dois pares
de tamanho e os três tempos. As barras de 95% reamostram as
trajetórias de cada condição. A faixa cinza marca 15,5% a 16,5%.

## 21 · Comparação interativa e teste de retomada

A página oferece os dois pares de tamanho e mostra as três
curvas com a mesma escala de diferença em cada painel. A
tabela identifica a raiz e a fração de réplicas em que ela é
única. Testei a página com dados sintéticos e também com o
arquivo anterior, que ainda não tem a seção de 16N.

Num banco curto, gravei quatro trajetórias com o motor compilado
e reabri o plano para acrescentar outras quatro. O CSV resultante
foi idêntico ao do Python em uma execução única. A primeira
conferência da coleta em andamento também reproduziu 112
prefixos históricos de 4N.

## 22 · Coleta completa e auditoria

A coleta de 1.008 trajetórias levou 10 min 35 s com dois
processos. Aplicou 924.844.032 portas de dois qubits. Cada
tamanho teve 336 trajetórias. Em 512 qubits, todas chegaram
a 8.192 camadas.

Conferi o SQLite, as chaves e dois arquivos CSV exportados
separadamente. As 496 leituras de 4N em comum com a coleta
anterior coincidiram nas quatro colunas. Reexecutei uma
trajetória por tamanho em Python até 16N. As doze leituras
de cada trajetória coincidiram com o motor compilado.

Os 24 testes passaram, e duas execuções da análise geraram
o mesmo resumo. Guardei os hashes dos três arquivos de 16N
e conferi os hashes do conjunto anterior.

## 23 · Leitura dos cruzamentos em 16N

O par 256–512 deu raiz única em 15,99% em 16N. Em 8N,
ela ficou em 15,95%. As curvas em 4N ainda tiveram duas
passagens de direções opostas. Na comparação pareada entre
8N e 16N, 90,73% das réplicas tiveram uma raiz em cada tempo.
O intervalo da mudança foi de −0,60 a +0,47 ponto percentual.

Conferi a figura renderizada e a troca de tamanhos no HTML
com os dados efetivos. O relatório documenta a sensibilidade
à janela, os dados e a reprodução do ensaio. A versão 1.1
inclui o HTML autônomo e a nova figura em PDF.

- [Versão 1.1 para download](https://github.com/luisplacco/emaranhamento-monitorado/releases/tag/v1.1.0)

## 24 · Plano dos anéis de 512 e 1.024 qubits

Fixei cinco taxas, 48 trajetórias por condição e leituras em
8N, 16N e 32N. Mantive as sementes de 512 qubits para conferir
as duas primeiras observações com a coleta anterior. A faixa
de interesse e o critério de cruzamento foram registrados
antes da simulação.

- [Protocolo de 32N](ensaio-32n.md)

## 25 · Medições em tabelas de 1.024 qubits

Ampliei o motor a 16 palavras de 64 bits por coluna. Cada
grupo de 16 colunas guarda um OR que inclui todos os bits
presentes no grupo. Encontro o pivô da medida e pulo os
grupos cujo OR não contém esse bit. As operações podem
adicionar bits ao OR de forma conservadora. Quando a
medição zera o pivô em todas as colunas, limpo o mesmo bit
no OR e recoloco o bit na coluna Z medida.

Em um ensaio de 2.048 camadas, a 16% e 1.024 qubits, o
motor agrupado levou 0,62 s. A varredura integral da tabela
levou 1,09 s sob a mesma sequência de portas e medidas, com
colunas e contadores idênticos. Os testes em Python também
conferiram paridade, medidas e as colunas dos anéis de
516 e 1.024 qubits.

## 26 · Retomada da varredura até 32N

O coletor grava cada trajetória assim que recebe as três
leituras. A fila mantém até duas tarefas por processo e
acrescenta outra quando uma termina. A coleta longa usa
uma tabela e um arquivo SQLite próprios.

Num plano curto, retomei quatro trajetórias de uma coleta
de oito e obtive um CSV idêntico ao da execução em
Python. Ao reexportar a coleta de 16N, o CSV publicado
continuou idêntico byte a byte.

## 27 · Conferências do motor e do cruzamento

Reexecutei uma trajetória de 1.024 qubits e taxa de 16% até
32.768 camadas com a varredura integral das colunas. Os doze
valores em 8N, 16N e 32N coincidiram com os do motor agrupado.

O analisador compara as leituras antigas dos mesmos marcos,
e um teste confirma que uma divergência no contador de
medições aleatórias interrompe a conferência. Rodei outra
vez a análise de 16N e reproduzi o JSON publicado. A
figura de 32N usa os mesmos intervalos de bootstrap e a
mesma faixa de referência em torno de 16%.

## 28 · Seletor dos ensaios no laboratório

O gráfico e a tabela exibem os três marcos do ensaio
selecionado. A página abre na série mais longa disponível
e permite acessar a coleta anterior. Testei a inicialização
com os dados de 16N e a mudança entre os dois ensaios com
uma série sintética. Registrei os comandos de coleta, retomada,
análise e montagem no guia de reprodução.

## 29 · Coleta completa e auditoria de 32N

A varredura levou 38 min 08 s com dois processos. São
480 trajetórias e 5.033.164.800 aplicações de portas
de dois qubits. As 240 trajetórias de 1.024 qubits
chegaram a 32.768 camadas.

Conferi a integridade do SQLite, as 480 chaves do plano e
o CSV reexportado. Nos anéis de 512 qubits, as 240 leituras
de 8N e as 240 de 16N coincidiram com as publicadas.
A trajetória de 1.024 qubits reexecutada com a varredura
integral também coincidiu com as observações do banco.

Dois resumos independentes saíram idênticos. Os 25 testes
passaram e o HTML foi conferido com os dados da coleta.
Comparei os hashes dos conjuntos publicados antes de 32N e
calculei os hashes dos novos arquivos.

## 30 · O cruzamento a 32N

O par de 512 e 1.024 qubits deu 16,25% em 32N. A raiz
foi única em 69,38% das réplicas. Em 16N, as diferenças
médias zeraram em 16,5% e 17%. Só 21,73% das réplicas
permitiram comparar duas raízes únicas em 16N e 32N.
O relatório registra as diferenças de I₃ perto da raiz
e a incerteza do deslocamento.

A versão 1.2 reúne o HTML autônomo, a figura em PDF e
os hashes dos dados da coleta. Conferi a figura renderizada
e a troca entre os dois ensaios no laboratório.

- [Versão 1.2 para download](https://github.com/luisplacco/emaranhamento-monitorado/releases/tag/v1.2.0)

## 31 · Plano para 64N

Fixei a grade de 15,50% a 16,50% com passo de 0,25 ponto
percentual. As três taxas centrais têm 64 réplicas de
simulação em cada tamanho e as pontas têm 16. As
observações em 16N, 32N e 64N vêm da mesma trajetória.
O plano preserva a chave das trajetórias já publicadas
em 1.024 qubits.

- [Protocolo de 64N](ensaio-64n.md)

## 32 · Sorteios compilados e tabelas de 2.048 qubits

Passei os estados dos dois geradores aleatórios do Python
ao motor compilado. O primeiro mantém a rejeição usada em
`randrange(720)`. O segundo usa os mesmos 53 bits de
`random()` e os compara a um limiar inteiro. Assim o motor
pode evoluir o circuito sem materializar as listas de
portas e locais de medição para cada bloco.

Organizei o suporte dos grupos para ler pivôs consecutivos.
Uma porta cujas duas entradas estão no mesmo grupo preserva
a validade do suporte atual. Testei taxas de zero a 100%,
paridades distintas e anéis de até 2.048 qubits. Os estados
dos sorteios, as colunas da tabela e os contadores
coincidiram com o simulador em Python.

Em uma medição de tempo a 16%, o motor fez 8.192 camadas
em 1.024 qubits em 0,63 s e 16.384 camadas em 2.048 qubits
em 3,28 s. Esses circuitos de teste usaram uma semente
separada da coleta.

## 33 · Retomada com contagens por taxa

O coletor recebe a contagem de trajetórias de cada taxa e
reabre o SQLite pelas chaves que faltam. Num plano curto,
completei quatro trajetórias, ampliei de forma desigual as
duas taxas e retomei as seis restantes. O CSV coincidiu
com o da execução em Python em uma única etapa. Também
reexportei o banco de 32N e confirmei o CSV anterior.

A compilação de conferência para Linux apontou uma
diferença entre os tipos de inteiros de 64 bits das duas
plataformas. Explicitei o tipo das máscaras vetoriais e
confirmei a compilação para Linux e Windows.

- [Gerador e leitura de bits do CPython 3.14](https://github.com/python/cpython/blob/3.14/Modules/_randommodule.c)
- [Amostragem de inteiros em Random](https://github.com/python/cpython/blob/3.14/Lib/random.py)

## 34 · Bootstrap com contagens diferentes

O leitor verifica as chaves de acordo com a contagem de
cada taxa. Cada condição mantém a própria contagem na
reamostragem, e uma única seleção de linhas fornece os
três tempos. Um ensaio sintético com três contagens
diferentes reproduziu deslocamento exatamente zero
quando as três leituras eram iguais.

Reexecutei a análise de 32N depois da alteração e
reproduzi o JSON publicado. A nova figura mantém as
três profundidades no mesmo gráfico e mostra os
intervalos amostrais junto a cada diferença de I₃.

## 35 · Três ensaios no mesmo laboratório

O seletor do laboratório passou a carregar 16N, 32N e 64N.
Cada ensaio liga ao próprio relatório e mostra os marcos
correspondentes. Testei a navegação com o arquivo publicado
e com uma série sintética de 64N. Registrei no guia os
comandos de compilação, coleta, retomada e análise.

## 36 · Conferência durante a execução de 64N

Reexecutei a trajetória de índice zero em 2.048 qubits e
taxa de 16%. Nesta segunda execução, o Python gerou as
portas e os locais de medida em blocos de 2.048 camadas.
A biblioteca aplicou esses blocos e registrou os mesmos
doze valores em 16N, 32N e 64N que a coleta com sorteios
compilados.

Na conferência durante a execução, 159 trajetórias estavam
completas. As 48 chaves de 1.024 qubits que também
constavam no CSV anterior coincidiram em 16N e 32N.
As taxas centrais seguem até 64 trajetórias por condição.
