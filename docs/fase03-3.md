# Fase 03.3 — M03 e a confirmação das gravações

**Decisão.** Manter o [PT-M03-lab v16](../patches/PT-M03-lab.json) em laboratório. O [gerador](../tools/m03.py) parte do original autenticado e reproduz internamente M01 e M02. Recusa a sobreposição a outro piloto. Não incorpora Clone Center experimental nem habilita salvamento.

## Falha confirmada

O RID 1418 importa WriteProcessMemory com retorno Int32 e contagem por referência em IntPtr. Os dois chamadores descartavam o indicador com pop, em IL_0014 de 1412 e IL_0012 de 1413. Convertiam a contagem em Int32 sem conferir a largura. O controle x86 reproduziu retorno normal de 604 com zero bytes para endereço nulo.

Na [matriz de chamadas](../matriz/fase03-chamadas.csv), 16 métodos descartam com pop os resultados das 262 chamadas a 602–605. Alterar apenas a contagem devolvida deixaria essas rotas livres para continuar. O temporizador 1394, registrado por 1388, contorna os quatro auxiliares e reutiliza a variável de saída sem validá-la.

| RID | Pedido real | Caminho | Chamadas externas aos auxiliares com pop |
|---|---|---|---:|
| 602 | 8 bytes | 1413 | 3 |
| 603 | 4 bytes | 1413 | 33 |
| 604 | 2 bytes | 1413 | 51 |
| 605 | 1 byte de um vetor de 2 | 1412 | 175 |
| 1394 | 2, 4 ou 8 bytes | 1413 em IL_005F, IL_00B1 e IL_0103 | — |

A [matriz M03](../matriz/m03.csv) registra os sete pontos, a abertura, o fechamento e os novos RVAs. Os RIDs 1412 e 1413 zeram a saída, exigem largura positiva, indicador diferente de zero e contagem exatamente igual ao pedido. Em 1412 a largura original é comprimento menos um. Em 1413 é o comprimento integral. A comparação precede a publicação da contagem. Divergência lança InvalidOperationException. A importação 1418 permanece intacta.

## Fechamento e limites

O finally externo começa após o retorno de 1409 e chama 1410 uma vez por abertura bem-sucedida, incluindo na saída excepcional. A recusa de abertura fica fora do bloco. Os quatro auxiliares usam leitores locais. O temporizador usa o campo 1477 e protege o lote inteiro. Somados aos 16 leitores de M02, os 21 consumidores agora têm fechamento protegido.

O CLR executa a tentativa de fechamento durante o desenrolamento da pilha. Uma falha de fechamento pode encobrir o erro inicial. Concorrência no campo compartilhado, encerramento abrupto e tratamento de exceções pela interface ou pelo temporizador continuam pendentes. Uma exceção interrompe a invocação atual. Não desativa eventos futuros nem desfaz bytes já escritos. Retorno e contagem completos também não comprovam endereço correto ou persistência.

## Verificação

O [ensaio CLR 4 x86](../tools/m03_x86.cs) usa apenas o processo de teste e memória privada, sem FM. Os endereços nulos exercitam a recusa. As quatro larguras são conferidas com sentinelas e releitura pelo M02. No lote de três registros, a segunda escrita falha, a primeira permanece e a terceira não ocorre. O campo 1495 volta a zero. Uma nova execução completa os três registros e fecha novamente.

Em réplicas instrumentadas, a matriz cruza dois serviços, retornos 0 e 1 e contagens −1, 0, 1, 2 e 3. Somente dois dos vinte casos devem passar. Em outro ensaio, a réplica reduz apenas o pedido nativo de dois bytes para um. A API atende ao pedido reduzido. A validação conserva a largura pretendida de dois. Com 72 inicial e 85 solicitado, o primeiro byte sozinho já produz 85. Com 328 inicial, o resultado parcial é 341. Ambos devem falhar. A restauração de 72 é explícita no teste. Esse cenário é induzido e não depende de falha espontânea do Windows.

O segundo leitor de CIL comparou 1.421 definições. Em relação ao M02, mudaram apenas 602–605, 1394, 1412 e 1413. Em relação ao original, mudaram 26 métodos. O arquivo mantém os 650.752 bytes de M02, com reutilização de espaços internos. O [teste de reversão](../tests/test_m03.py) exige igualdade byte a byte com o original de 649.728 bytes e recusa arquivo truncado. A restauração requer o backup validado pelo manifesto.

Para reproduzir na raiz com Python no PATH e FMRTE_EXE apontando para o original, use Windows PowerShell 5.1 de 64 bits.

```powershell
python -m unittest discover -s tests -p test_m03.py -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File .\tools\m03_x86.ps1 -Original $env:FMRTE_EXE
```

[Execução Windows do commit f080ee0](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53333263526) concluída com 146 testes aprovados. O CLR x86 confirmou as quatro larguras, as quatro recusas, as quatro releituras, a interrupção e repetição do lote, os dois casos de escrita curta e os vinte cenários de retorno e contagem.
