# Fase 03.5 — H02 na build 52395

**Resultado de laboratório.** O original pode escrever no objeto apontado pelo sobrenome quando ele satisfaz os comparandos clínicos antigos. Duas escritas foram reproduzidas em memória sintética com marcadores deliberadamente escolhidos. Isso demonstra o caminho de execução e não estabelece que houve corrupção em uma partida.

## Reconstrução da colisão

O ponteiro da ficha ocupa o campo 729. Os construtores 744 e 745 selecionam tipo 0. Os RIDs 19, 279, 422 e 1154 chamam 746 com tipo 1 e referência obtida por getCoachPtrAtIndex. No original, 747/000E e 749/000C usam o campo estático 865, inicializado com 48 por 754, antes de distinguir os perfis. Em 747/01E2 o ramo híbrido lê o sobrenome pelo campo 1275, também com deslocamento 48.

A conferência estática de fm.exe repetiu a [extração RTTI](https://github.com/marcosvilhena87/FMRTE2008.patches.00/blob/main/tools/rtti52395.py) com 62 tabelas e 175 entradas de hierarquia. O SHA-256 observado foi 157f484be2ead4ab27006d1002c2c666a7228197b88b14c8d026e76f31b1d62d. A [coleta anterior](fase02-13-1.md) distingue o bloco clínico da referência de nome. A [matriz H02](../matriz/h02.csv) fixa a convenção de entrada. Deslocamentos em decimal e posições IL em hexadecimal.

| Perfil | Entrada | PLAYER O | PERSON P | Referência clínica | Sobrenome |
|---|---|---|---|---|---|
| Jogador | O | entrada | O+236 | O+48 | O+284 |
| Jogador-técnico | P | P−292 | entrada | O+48 | O+340 |

Para o híbrido, P−292 é apenas candidato. O [gerador](../tools/h02.py) exige tipo, alinhamento, intervalo, deslocamentos compatíveis e duas assinaturas antes de consultar O+48. Recusa a base híbrida apresentada como jogador comum. O bloco B apontado por O+48 deve ser alinhado, não nulo, separado da ficha e não conter o endereço do sobrenome. As assinaturas de O e P, a referência clínica e a condição de separação do sobrenome são verificadas novamente. Isso não trava a memória nem impede uma corrida após verificar.

| Coleção em B | Marcador exigido | Contagem | Comparando antigo |
|---|---|---|---|
| Lesão em +12 | 0x015E9848 | +20 | 0x015E9858 |
| Suspensão em +24 | 0x015E9884 | +32 | 0x015E9894 |
| Dias no exterior em +36 | 0x015E98FC | +44 | ausente |

## Decisões e limitações

- 747 usa B validado em V0. Conserva as guardas originais de H01 e o ramo legítimo de sobrenome. A divergência de 16 bytes continua. Uma ficha pode exibir contagens ausentes ou desatualizadas. A presença das tabelas não comprova integridade de vetores ou elementos.
- 749 omite as chamadas diretas a 605 para as duas contagens e a gravação de sobrenome por 603. Isso também suspende edições legítimas desses campos pelo método. A gravação híbrida é recusada antes dos gravadores, mesmo com B válido, até resolver P02. No comum permanecem os demais envios, inclusive três referências de identidade e chamadas aninhadas. A proteção não é transacional.
- A base autenticada é a [v17](fase03-4.md), com M01, M02, M03 e A05. A comparação independente de 1.421 definições identificou somente 747 e 749 diferentes da v17 e 29 métodos diferentes do original. O clique não foi reescrito. A regressão A05 em réplica separada não equivale a homologação integral do Clone Center com v18.
- O [manifesto](../patches/PT-H02-lab.json) exige o editor original. Os novos corpos CIL ficam em área de leitura acrescentada após os recursos de .rsrc, fora do diretório de recursos. Os RVAs dos métodos mudam. Os dados dos recursos e de .reloc são preservados. A imagem cresce 3.072 bytes sobre a v17, para 653.824 bytes. O backup autenticado permite recuperar os 649.728 bytes originais. A indicação de build no manifesto não autentica automaticamente o processo em execução.

## Testes

O [ensaio Windows](../tools/h02_x86.cs) opera exclusivamente em um bloco privado de 2.048 bytes do próprio processo. O controle original recebe o endereço PERSON. As guardas antigas encontram os dois marcadores simulados dentro do objeto de nome e alteram os bytes +20 e +32. No piloto, o teste confere o bloco inteiro, permitindo apenas as três gravações esperadas no jogador comum. O caminho positivo de 747 é isolado em réplica que dispensa os objetos aninhados e a resolução de textos. Os vetos são ensaiados nos métodos do piloto.

Para reproduzir com Python no PATH e FMRTE_EXE apontando para o original, executar na raiz em Windows PowerShell 5.1 de 64 bits.

```powershell
python -m unittest discover -s tests -p test_h02.py -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File .\tools\h02_x86.ps1 -Original $env:FMRTE_EXE
```

A [execução Windows do commit 92bc09b](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53334908507) aprovou os 152 testes e os ensaios CLR 4 x86. Foram 52 vetos no piloto (13 cenários × 2 perfis × 2 métodos), dois sobrenomes lidos corretamente na réplica e quatro recusas adicionais por deslocamentos alterados. A reversão byte a byte e a recusa de arquivo truncado passaram. Nenhuma partida foi aberta ou modificada.
