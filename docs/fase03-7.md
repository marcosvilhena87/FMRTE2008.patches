# Fase 03.7 — Ano de nascimento em Detalhes

**Decisão de laboratório.** A [v20](../patches/PT-M05-lab.json) testa o salvamento exclusivo do ano de nascimento no jogador comum da build 52395. A tela continua com os demais controles visíveis. Alterações de nacionalidade, valor e preço são ignoradas por esse piloto. Não distribuir como substituição do salvamento geral.

## Auditoria

A [matriz](../matriz/m05.csv) usa offsets IL do original em hexadecimal e deslocamentos de dados em decimal. A carga 422 obtém a seleção, chama 1097 para converter o ordinal iniciado em zero e preenche o DateTimePicker. O modelo de PlayerInfo conserva os campos 717 e 718 lidos por 715. O escopo do conflito é o valor presente no modelo no início da operação e a correspondente releitura externa.

| RID | Evidência no original | Decisão sobre a v19 |
|---|---|---|
| 423 | Em 0047 e 006D altera ano e dia localmente. Pode alterar país e valores. Em 0156 chama 749 sem exigir edição do ano. | Substituir somente este método no piloto. |
| 716 | 40 locais de escrita distribuídos pelos dois ramos. No comum, 02BF envia peso, 0367 ordinal e 037F ano. | Evitar a chamada geral. Manter o corpo. |
| 749 | Em 0083 pode chegar a 716. Também despacha personalidade, posições, atributos e contratos. | Preservar os outros cinco chamadores, RIDs 20, 1085, 1144, 1145 e 1146. |
| 1233 | Salvamento de treinador com 26 chamadas diretas aos auxiliares de escrita e três despachos aninhados. Recebe chamadas de 206 e 264. | Preservar a rota independente. |

As contagens são locais estáticos de código. Não representam o total de escritas de uma execução. O [gerador](../tools/m05.py) não altera 716, 749 ou 1233. As demais rotas amplas de M05 seguem pendentes.

## Critérios da escrita

1. Exigir a seleção de jogador comum, a mesma base O no jogador e em PlayerInfo, índice válido, endereço alinhado, ID positivo e ponteiro correspondente na tabela. Confirmar PLAYER em O, PERSON em O+236 e o ID em O+256.
2. Ler a data do controle uma vez. Conferir o ordinal do ano escolhido e reconstruir a mesma data civil no ano da ficha. Se mudar o dia ou o mês, ou se o ordinal precisar mudar por causa de ano bissexto, recusar. O piloto conserva O+308.
3. Comparar dia e ano atuais com a ficha. Sair sem chamar gravador quando não houver edição. Divergência externa também bloqueia a operação se a memória já contiver o ano desejado.
4. Revalidar seleção, identidade e data antes da única chamada a 604 em IL_02A3. Exigir dois bytes em O+310. Confirmar novamente seleção, identidade, ordinal e ano por M02. Só então chamar 705 em IL_0371 para atualizar a ficha.

A gravação utiliza os serviços de [M01](fase03-1.md), [M02](fase03-2.md) e [M03](fase03-3.md). O caminho não depende de ler ou regravar peso, nome, contratos, clínica ou posições. Conserva as intervenções de A05, H02 e H01 na [base v19](fase03-6.md). A indicação de build no manifesto e os marcadores de tipo não autenticam o processo em execução.

## Limites e reprodução

A comparação e a escrita não são atômicas. Uma alteração concorrente entre as duas pode escapar à verificação. Em falha, a ficha não recebe o novo ano. É necessário recarregar antes de prosseguir. O piloto não compensa automaticamente bytes já enviados. A reversão do executável usa o backup autenticado e não reverte uma partida.

O segundo leitor CIL comparou as 1.421 definições. Apenas 423 mudou frente à v19. São 30 métodos diferentes do original. O novo corpo de 887 bytes ocupa a extensão após os recursos. A imagem cresce 1.024 bytes para 656.384. Os [testes](../tests/test_m05.py) verificam escopo, integridade do restante da imagem, rejeição de sobreposição, arquivo truncado e restauração byte a byte dos 649.728 bytes originais.

O [ensaio x86](../tools/m05_x86.cs) usa DateTimePicker e um bloco privado de 4.096 bytes do processo de teste. Os objetos da tela e os valores carregados são preparados por reflexão. Não há partida, fluxo completo de interface nem teste de persistência. Para reproduzir na raiz com Python no PATH e FMRTE_EXE apontando para o original, use Windows PowerShell 5.1 de 64 bits.

```powershell
python -m unittest discover -s tests -p test_m05.py -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File .\tools\m05_x86.ps1 -Original $env:FMRTE_EXE
```

## Resultado

A [execução Windows do commit 71bfdfe](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53337461384) aprovou 159 testes e os ensaios CLR x86. A primeira implementação encontrou uma restrição de acesso a campos privados. A versão validada usa os getters públicos de jogador e data.

O ciclo de 31 de janeiro de 1983 para 1979 e de volta para 1983 preservou os 4.094 bytes externos ao ano. Em outro caso o peso externo de 85 permaneceu intacto mesmo com 72 na ficha. Houve 16 vetos de perfil, identidade, conflito e calendário. Uma réplica que lança na entrada do gravador confirmou a ausência de chamada sem edição. O retorno simulado de dois bytes sem escrita foi rejeitado na releitura. Uma escrita reduzida a um byte produziu 1979 em memória, mas M03 recusou o resultado, o modelo reteve 1983 e a repetição encontrou conflito.
