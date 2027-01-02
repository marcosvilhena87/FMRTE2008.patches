# Fase 03.2 — M02 e o ciclo de leitura

O [PT-M02-lab v15](../patches/PT-M02-lab.json) parte do original autenticado e incorpora [M01](fase03-1.md). Uma entrada já corrigida é recusada. A fase não habilita salvamento nem requer uma partida.

## Evidência no original

O RID 1417 importa ReadProcessMemory e devolve um indicador booleano, além da contagem por referência. A assinatura foi preservada. No RID 1411, IL_0016 chama 1417 e IL_001B descarta o indicador com pop. O método entrega o vetor mesmo quando a contagem diverge do pedido. Bytes sem preenchimento podem virar zero ou completar um valor parcial. No controle x86, o RID 598 original aceitou o endereço nulo como Int16 zero.

No [gerador](../tools/m02.py), a contagem de saída começa em zero. IL_001B rejeita retorno falso e IL_001F rejeita qualquer diferença de tamanho. Ambos levam a InvalidOperationException em IL_0026. Só o sucesso integral publica contagem e vetor. Para dois bytes, 00 00 é um zero válido. Um único 00 é falha. Pedidos de tamanho zero continuam sujeitos ao mesmo critério.

## Cobertura

A [matriz por RID](../matriz/m02.csv) contém deslocamentos IL hexadecimais, larguras e novos RVAs. As 22 chamadas são pontos estáticos, alguns dentro de laços.

| Consumidores | Pontos | Efeito da falha |
|---|---:|---|
| 594–596 | 3 | Interromper obtenção de texto por bloco, comprimento ou byte |
| 597–601 | 5 | Impedir conversão ou entrega do vetor incompleto |
| 1344–1348 | 11 | Interromper a varredura do campo 1460 inclusive nos blocos de 20.480 bytes |
| 1372–1374 | 3 | Interromper a varredura do campo 1470 com pedidos de 2, 4 ou 8 bytes |

Depois do retorno normal de 1409, cada leitor entra em try e executa a chamada existente a 1410 em finally na saída normal ou excepcional. Uma abertura recusada fica fora do bloco para evitar fechar um identificador anterior. Os quatro finally internos de 1345–1348 permanecem. M01 só limpa o identificador após fechamento bem-sucedido.

A garantia é executar a tentativa de fechamento durante o desenrolamento normal do CLR. Falha em 1410 pode encobrir a exceção de leitura. Encerramento abrupto, troca concorrente do leitor e sincronização de mutex ficam fora da garantia. Resultados de iterações anteriores podem permanecer. Ainda falta tratar a propagação na interface e revisar os gravadores 602–605 e 1394 em M03.

## Reversibilidade e ensaio

A imagem aumenta de 649.728 para 650.752 bytes. Os RIDs 594, 1344 e 1372 ocupam a extensão de .text e os demais leitores são redistribuídos nos intervalos dos grupos. Os dados de .rsrc e .reloc permanecem idênticos, com deslocamentos físicos ajustados. A comparação independente de CIL nas 1.421 definições identificou 19 métodos alterados, incluindo 1409, 1410 e 1411. O manifesto fixa os dois SHA-256. A reversão depende do backup original verificado. Os [testes](../tests/test_m02.py) comparam todos os bytes e recusam uma imagem truncada.

O [ensaio CLR 4 x86](../tools/m02_x86.cs) usa o próprio processo. Compila os 16 leitores, verifica as regiões protegidas, aceita quatro zeros numéricos, rejeita oito acessos inválidos e relê 72 em 598. Em cópias instrumentadas, interrompe os oito métodos de varredura após abrir e verifica o campo 1495 zerado. Outra simulação cruza indicador falso ou verdadeiro com 0, 1, 2 e 3 bytes para pedido de dois. Apenas verdadeiro com dois passa. A leitura parcial foi simulada. A varredura integral em jogo e a interface não foram homologadas.

Para reproduzir com Python no PATH e FMRTE_EXE apontando para o original, a partir da raiz no Windows PowerShell 5.1 de 64 bits, execute

```powershell
python -m unittest discover -s tests -p test_m02.py -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File .\tools\m02_x86.ps1 -Original $env:FMRTE_EXE
```

[Execução Windows](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53322425347) com os 142 testes aprovados e os ensaios CLR x86 concluídos no commit 403d093.
