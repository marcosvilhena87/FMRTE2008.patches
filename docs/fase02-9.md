# Fase 02.9 · Auditoria do PT-A06-peso-lab

**Conclusão.** A v10 comprova a política de um campo em banco sintético. A troca de 749 afeta qualquer chamador, o construtor 744 fixa o perfil comum e a leitura substituta de 598 não representa falha nativa. Portanto a v10 permanece como controle histórico. A [v11](../patches/PT-A06-lote-lab.json) entrega o lote validado a um hospedeiro de testes. A política seletiva fica no hospedeiro e não integra o editor utilizável.

## Seis chamadores

Os [testes independentes](../tests/test_a059.py) percorrem os limites de instruções da imagem original. Conferem também a igualdade integral dos cinco métodos fora do Clone Center e do próprio 749 na réplica v11.

| RID | Método | IL original | v11 |
|---|---|---|---|
| 20 | playersPrefMoves.save | 001C | intacto |
| 423 | personInformation.save | 0156 | intacto |
| 1085 | cloneCenter.btnClone_Click | 0304 | lote entregue sem chamar 749 |
| 1144 | clubsPlayers.btnHealAll_Click | 0085 | intacto |
| 1145 | clubsPlayers.btnUnbanAll_Click | 0085 | intacto |
| 1146 | clubsPlayers.btnInspireTeam_Click | 013F | intacto |

A v10 conserva os cinco pontos externos, mas todos chegam ao mesmo corpo de peso. Na [réplica v11](../tools/a059.py) o evento 1085 valida a seleção e entrega o vetor privado V11 pela lista descartável antes de redirecionar ponteiros. O contador de serviços deve continuar zerado. O controle positivo posterior chama 749 em cópias sem vínculos e captura 113 operações por ficha em serviços simulados. Ele não executa as cinco telas. O ensaio também não exerce as caixas de diálogo do evento.

## Perfis e exclusões

O construtor 744 grava zero em Player.type. O [hospedeiro CLR](../tools/a059_x86.cs) injeta o perfil nos campos 744 de Player e 724 de PlayerInfo após a carga sintética. O 716 original seleciona dois percursos com ordens diferentes. O teste confere o peso pelo deslocamento 764 no comum e 1293 no híbrido e cruza a ordem de gravação com a classificação da v9. Os números são RIDs dos campos de deslocamento. Não são endereços de uma partida. A identificação automática de jogador-técnico segue aberta.

| Opções | Grupo | Campos autorizáveis por destino |
|---|---|---:|
| 0 | Nome e sobrenome | 2 |
| 1, 2 | Nome comum e ponteiro de nacionalidade | 1 cada |
| 3 | Dia/mês e ano | 2 |
| 4 | Personalidade | 8 |
| 5 | Atributos, com propensão a lesões protegida | 53 |
| 6 | Posições | 25 |
| 7, 8 | Valor e preço pedido | 1 cada |
| 9–12 | Jogos e gols internacionais e de base | 1 cada |
| 13, 14 | Altura e peso | 1 cada |

A política experimental autoriza até 100 dos 113 valores. Os 12 sem opção própria permanecem protegidos, incluindo suspensão, lesão, CA, PA, moral, reputações, condição, ritmo, desgaste e movimentos preferidos. Por precaução, protege também a propensão a lesões (859), distinta de uma lesão ativa. O banco usa chaves sintéticas e inteiros de 32 bits. Não valida ponteiros reais, cópia de nomes em outro processo ou a parte alta de movimentos preferidos. Contrato, empréstimo e Relations ficam fora do banco. Verificam-se as referências e os dois marcadores clínicos da origem e dos três destinos. Isso não comprova o conteúdo integral das estruturas externas.

## Falhas de leitura

No original, 1411 aloca o vetor antes de chamar 1417 e descarta o booleano em IL 001B. O RID 598 converte o vetor sem conferir o total lido. Comprimento correto não prova leitura válida. A réplica remove a chamada nativa e injeta sucesso e contagem. A saída é −1 para falha ou a contagem informada. O hospedeiro recebe o vetor e só aceita o valor do banco se a largura e a contagem coincidirem. Os bytes nativos não são lidos.

Para cada perfil, testar 1, 2 e 4 bytes no segundo destino, em quatro momentos (origem, ficha inicial, comparação, confirmação) e quatro falhas (falso com contagem cheia, zero, curta e excessiva). Para um byte, curta e zero coincidem. Em falha de confirmação há duas tentativas e uma confirmação. Nos outros casos há uma tentativa confirmada. O terceiro destino fica intacto. Não existe reversão automática de efeitos parciais.

## Reversibilidade

A comparação independente pelo CILReader de FM2008.mapping encontrou 17 corpos diferentes entre 1.421 definições frente ao original, incluindo instrumentação da v9. São 3.800 bytes diferentes no arquivo completo. Frente à réplica de valores da v9 mudam apenas 50 posições, 34 em 1085 e 16 em 1411. Não se demonstrou mínimo global. A receita parte sempre do original, verifica hashes, restaura o arquivo byte a byte e recusa imagem truncada.

~~~powershell
py -3 -m unittest discover -s tests -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File tools/a05_x86.ps1 -Original $env:FMRTE_EXE
~~~

## Resultado

A [execução no Windows CLR 4 x86](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53233932193/job/164853296781) aprovou 76 testes Python e os dois perfis. Por perfil foram 34 máscaras (15 isoladas, 15 complementares, nenhuma, todas e duas alternadas) e 48 injeções de falha. Com todas as opções marcadas, zero gravações no banco seletivo. A build 52395 permanece bloqueada. Nenhuma partida foi aberta.
