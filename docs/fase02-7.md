# Fase 02.7 · Auditoria do PT-A05.4

**Decisão**. Manter a v8 reproduzível e separar o [PT-A05.5 experimental](../patches/PT-A05.5-lab.json) como v9, aplicado diretamente ao original. Os dois pilotos continuam restritos ao laboratório.

## Revisão dos 912 bytes

O leitor independente CILReader de FM2008.mapping comparou as 1.421 definições nas três imagens. Só o RID 1085 divergiu. O primeiro byte CIL fica em 0x301E0. A tabela conta posições diferentes frente ao original em intervalos fixos, inclusive onde um bloco foi deslocado.

| Região na imagem original | v8 | v9 |
|---|---:|---:|
| Cabeçalho do método | 1 | 1 |
| IL 0 a 294 | 264 | 271 |
| IL 295 a 735 | 403 | 0 |
| IL 736 a 939 | 197 | 191 |
| Últimos 76 bytes da janela | 47 | 47 |
| Total | 912 | 510 |

A v8 deslocou 441 bytes intactos de IL 295 para 466. A v9 conserva esses bytes em 295, inclusive os saltos das 15 opções. O saldo é de 402 posições a menos (44,1%). A redução é demonstrada em relação à v8. Não foi provado um mínimo global. Os [testes](../tests/test_a057.py) fixam o hash, o exterior do método, a assinatura local e a captura. São 981 bytes de código, três de alinhamento, 28 de exceções e quatro de reserva. O executável mantém 649.728 bytes.

## Fluxo e mensagens

O [gerador](../tools/a057.py) usa V11[0] para a origem privada e as posições seguintes para destinos. Antes de 749, valida intervalo, chave contra a origem, ponteiro, ID e duplicidades por identidade resolvida. Mantém a comparação com a ficha da tela. Só então limpa Contract e Loan na cópia, redireciona os ponteiros e usa Relations do destino. Um novo clique relê a origem. Há custo quadrático de comparação, sem garantia de atomicidade se a tabela mudar ou se as opções forem alteradas durante a operação.

A v8 perdeu a segunda caixa de erro. A v9 recompõe o detalhe com duas concatenações, preservando Message, Source, InnerException, literais e ordem. Conserva as duas chamadas Show e o bloco de sucesso. Na [réplica](../tools/a057_lab.py), a primeira mensagem é capturada e a segunda é entregue ao teste como texto de exceção. A verificação dinâmica cobre veto com InnerException nula. Não avalia a apresentação visual.

## Reprodução

Com o editor original em FMRTE_EXE e o jogo em FM_52395_EXE, executar no PowerShell a partir da raiz.

~~~powershell
py -3 -m unittest discover -s tests -v
py -3 -m tools.preparar_52395 $env:FMRTE_EXE $env:FM_52395_EXE --versao 9
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File tools/a05_x86.ps1 -Original $env:FMRTE_EXE
~~~

O verificador confirmou os dois hashes, aplicou o piloto em diretório temporário e comparou integralmente o arquivo recuperado. O teste rejeita backup adulterado. A reversão cobre o editor em disco. Não desfaz gravações no jogo.

## Evidência e limites

A [execução 17 no Windows](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53231926765/job/164846771711) passou nos 68 testes e no JIT do piloto em CLR 4 x86. O evento foi invocado em réplicas isoladas. O ensaio inicial de 498 bytes foi substituído para preservar o veto explícito pelo índice. O teste intermediário usava o alinhamento da v8 e foi corrigido para 984.

* Os 35 casos reutilizados da v8 aparecem com o prefixo A056 após JIT_OK RID1085 v9. Incluem 15 vetos sem envio, três destinos, nova leitura de peso, erro após 118 envios registrados e retorno zero. A origem foi carregada uma vez em cada lote válido. Conferiram-se a ficha da tela e suas referências contratuais e Relations.
* O [oráculo de valores](../tools/a057_x86.cs) comparou 19 máscaras (15 individuais, nenhuma, todas e duas alternadas) × 3 destinos × 113 valores, totalizando 6.441 comparações. Cada campo recebeu uma marca sintética. A verificação cobre os valores observáveis no registro de serviços, com conversão para 32 bits. Não comprova os endereços reais nem os bits superiores de campos de 64 bits.
* Mesmo com tudo marcado, houve 339 tentativas. As opções escolhem valores e não impedem o reenvio, inclusive de campos clínicos. O retorno zero ainda passa sem exceção e uma falha intermediária pode deixar efeito parcial. A06, M03 e M05 impedem liberar a build 52395. Nenhuma partida foi aberta.
