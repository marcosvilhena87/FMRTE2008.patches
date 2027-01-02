# Fase 02.5 · Auditoria do PT-A05.3

**Decisão para a build 52395** — aprovar a verificação de arquivos e manter a gravação em partida bloqueada. O isolamento contratual continua passando nos ensaios instrumentados. Seleção, releitura e falhas de gravação ainda permitem efeitos indesejados. Não houve mudança no manifesto nem na imagem do piloto.

## Revisão independente do RID 1085

A comparação dos 1.421 métodos pelo leitor CIL de FM2008.mapping identificou somente 1085 no piloto. A [verificação independente](../tests/test_a055.py) examina o cabeçalho de 940 bytes de código, maxstack 4, os seis desvios, a transferência de Relations e a igualdade fora de IL 001E–00FB. A substituição inversa do intervalo recuperou o original inteiro. A reversão por backup também passou. São 212 bytes diferentes em 222 posições possíveis. A comparação não demonstra que esse seja o mínimo teórico.

| Intervalo IL | Observação |
|---|---|
| 001E–0035 | Obtém a chave por unbox e veta índice negativo ou igual ao da origem. |
| 0036–004F | Resolve o destino e rejeita ponteiro nulo ou coincidente. |
| 0050–0080 | Constrói instâncias privadas e verifica o ID relido e a identidade do destino. Os vetos convergem em 007F, com exceção genérica. |
| 0081–00FB | Redireciona o ponteiro, limpa os campos 739 e 740 e reaproveita os ponteiros dos quatro subobjetos. Relations vem do destino em 00F0 e 00F5. |
| 00FC em diante | Preserva as exclusões e a chamada a 749. A caixa de sucesso original não atesta a quantidade gravada. |

## O que o novo ensaio mede

A [réplica](../tools/a055.py) mantém o piloto até o fim da enumeração e modifica apenas os diálogos e a propagação de erro na cauda de 1085. Mantém integrais 744, 749, 357, 364, 673, 716, 845 e 959. Os carregadores e construtores auxiliares criam objetos sintéticos. O RID 780 devolve a chave como ponteiro e 599 devolve zero. Os serviços 602–605 registram endereço e valor em um vetor privado, com apenas os 32 bits inferiores do argumento de 64 bits. Nenhum byte é escrito no jogo.

A [execução 10](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53229811917) detectou acesso privado ao campo de peso na montagem da ficha. A [execução 11](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53229923827/job/164840344836) passou após usar o setter 693. O SHA-256 da réplica descartável é cb868dfe02fed23083bb14e1060e4b907dbb1e336a05035466c42afec6a40d9f.

## Decisões por risco

| ID | Resultado no CLR x86 | Correção a investigar |
|---|---|---|
| A03 | Lista vazia termina sem erro. Índices repetidos permitem 226 tentativas. Um alvo válido antes da própria origem já recebe 113 tentativas. | Validar a lista inteira antes do primeiro envio, inclusive limites, índices, ponteiros e IDs repetidos. |
| A04 | No mesmo painel o peso alternou 10, 20 e 10 sem, com e sem exclusões. O modelo inicial manteve peso 10. Uma mudança na leitura seguinte produziu 15 mesmo com o ID preservado. | Conservar o isolamento. Exigir comparação dos valores da origem antes de cada destino e interromper em divergência. |
| A06 | As 15 exclusões juntas mantêm 113 chamadas. Elas trocam os valores enviados. | Separar exclusão de campo e autorização de escrita. Medir com seleção vazia de alterações e uma única alteração permitida. |
| M03 | Os 113 retornos simulados de zero bytes não provocaram erro. | Propagar tamanho e sucesso até o evento. Não declarar sucesso nem repetir automaticamente. |
| M05 | O vetor limitado interrompeu o segundo destino após 113 + 5 registros. O terceiro não foi atingido. | Confirmar por campo e identificar o estado parcial. A exceção artificial não comprova recuperação nativa. |

As 113 tentativas incluem 8 de personalidade, 20 de informações, 25 de posições, 54 de atributos, 4 de identidade e 2 clínicas. Ao fechar as guardas clínicas, restaram 111. Não são 113 mudanças comprovadas. A contagem depende das guardas e do perfil sintético. O [mapa de operações](https://github.com/marcosvilhena87/FMRTE2008.mapping/blob/f0050e9a310cc3b7761701e8519fd10264a27f3e/operacoes/coletivas.csv) identifica 12 locais sem exclusão no destino, incluindo lesão, suspensão, movimentos preferidos, condição física, ritmo, desgaste, três reputações, CA, PA e moral.

## Preparação controlada da 52395

A [execução final 12](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53230002925/job/164840600307) na revisão 36a57ac passou nos 57 testes Python e nos 14 cenários AUDIT55, incluindo retornos curtos e exceções esperadas. O verificador de arquivos foi executado localmente contra os dois binários. Ele não abre processos nem deixa uma cópia executável na pasta de trabalho.

```powershell
py -3 -m tools.preparar_52395 $env:FMRTE_EXE $env:FM_52395_EXE
```

| Arquivo | SHA-256 conferido |
|---|---|
| Editor original e restaurado | e7ba25394eb1f69fc73814a4cbe198a45a5681670f7472a07d9ba9f2a0b3fb07 |
| fm.exe 52395 | 157f484be2ead4ab27006d1002c2c666a7228197b88b14c8d026e76f31b1d62d |
| PT-A05.3 isolado | 7f1aaaea2e0e4b74b3edfcf730a6032e959099f9bd639ae3b686fb8b26a6b23d |

Aplicar a [matriz de controle](../matriz/controle52395.csv) na ordem indicada. Somente a etapa 00 foi concluída em arquivos reais. Não há homologação em partida.

1. Preservar a partida base fechada, registrar seu hash e criar cópias independentes para cada imagem. Pausar o jogo e desativar o salvamento automático nas cópias. Não combinar o piloto com P07.
2. Inicialmente só observar. Escolher jogadores comuns, uma origem e dois destinos com identidades distintas e vínculos distinguíveis. Registrar em duas leituras os IDs, vínculos, valores contratuais, empréstimos, Relations, estado clínico, posições MAE/MAC/MAD e os 12 campos sem exclusão. Usar controladores de referência apenas em réplica para os casos de risco.
3. Antes de qualquer escrita, exigir aprovação dos casos 03–07 e um meio de medir transferências sem depender da mensagem do editor. O critério de zero envios sem alteração é uma proposta conservadora desta auditoria. Enquanto os bloqueios persistirem, não iniciar os casos 08–10.
4. Quando liberado, testar primeiro um campo permitido em um destino. Registrar antes, primeira gravação, releitura e reabertura. Não repetir a gravação para corrigir um efeito inesperado. Comparar por ID e conteúdo após reiniciar, pois endereços podem mudar.
5. Em divergência, congelar a coleta, registrar último campo confirmado e destino incerto, fechar sem salvar, descartar a cópia e revalidar o original. Reverter o editor nunca restaura uma partida.
