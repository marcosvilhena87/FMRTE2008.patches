# Fase 02.4 · Clone Center e contratos no CLR x86

**Escopo** — homologação em memória privada. A receita PT-A05.3 continua intacta. As réplicas temporárias não devem ser usadas em partidas.

## Como a medição funciona

O [gerador](../tools/a054.py) parte do SHA-256 original e da réplica da Fase 02.3. Restaura a chamada 1085/0304 a 749 e conserva a janela 749/00AE–00D3 com os dois despachos virtuais em 00BC e 00CF. Os métodos 357 e 364 são executados integralmente. A instrumentação mede as saídas desses dois métodos em 602–605, sem alterar seus corpos. Os quatro serviços contam as tentativas e somam os endereços simbólicos sem abrir processos. O restante de 749 é substituído por contadores e pontos de falha. As rotas de identidade, clínica, posições e atributos não são gravadas.

A comparação independente de 1.421 métodos com o leitor de FM2008.mapping encontrou diferenças apenas em 602–605, 749 e 1085. O [hospedeiro](../tools/a054_x86.cs) usa controles Windows privados e objetos sintéticos. Os campos estáticos usados nos contadores pertencem exclusivamente à imagem descartável. Nenhum binário foi publicado.

## Controles positivos

Na [execução 7](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53229022627/job/164837402741), a entrada direta em 749 comprovou que as guardas distinguem os quatro estados. Os endereços sintéticos da origem são 1000 e 2000. Os do destino na contraprova são 3000 e 4000.

| Estado | Tentativas | Soma dos endereços |
|---|---:|---:|
| Sem vínculos | 0 | 0 |
| Contrato apenas | 12 | 12.000 |
| Empréstimo apenas | 6 | 12.000 |
| Ambos | 18 | 24.000 |
| Ambos com retorno de zero bytes | 18 | 24.000 |

**Falha silenciosa confirmada na réplica** — quando os auxiliares retornaram zero, os gravadores consumiram os resultados com pop e 749 atingiu o fim. Uma exceção lançada e um retorno curto produzem comportamentos distintos. O isolamento A05 não corrige M03.

Nos 22 cenários da réplica instrumentada, cinco vetos impediram a entrada em 749. Os demais 17 cobriram as 15 exclusões individuais, todas e nenhuma. Houve 17 entradas, 17 conclusões e zero tentativas contratuais. O teste verificou as referências no destino e a atribuição de Relations à cópia de trabalho.

Em três chamadas consecutivas com o mesmo painel houve zero tentativas. A contraprova retirou apenas as duas atribuições de null em 14 bytes. As três chamadas produziram 54 tentativas e soma 72.000, compatível com reenvio à origem. Esse controle mede a sensibilidade do teste e não representa 54 alterações reais.

## Três destinos na mesma chamada

A [execução 8](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53229266182/job/164838196232) falhou no ensaio adicional. O token 0A000219 espera int32[] e a réplica fornecia um índice escalar. A [correção](https://github.com/marcosvilhena87/FMRTE2008.patches/commit/182de577749976c397d8cc8ca39e5eb63ad3a5f5) usa ArrayList.get_Item(int32), token 0A0000FC. A falha ocorreu no suporte de teste. Os testes Python anteriores não detectavam incompatibilidade de assinatura no CLR.

A variante de sequência substitui apenas 1085/001E–0055 da réplica instrumentada. Ela usa três chaves sintéticas já validadas e três cópias privadas da mesma origem. Os cinco vetos de seleção pertencem ao ensaio separado. Um único clique percorre a lista real de controles da réplica. O teste verifica o vínculo de Relations por destino, os contratos, o empréstimo e o ponteiro de cada modelo, inclusive do terceiro quando ocorre falha no segundo.

A [execução 9 no Windows](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53229387251/job/164838591941) aprovou os 52 testes, as réplicas anteriores e o novo ensaio A054_CLR_X86_OK. A suíte local também passou com o executável original.

| Segundo destino | Entradas em 749 | Conclusões de 749 | Tentativas contratuais |
|---|---:|---:|---:|
| Sem falha | 3 | 3 | 0 |
| ID da cópia diverge | 1 | 1 | 0 |
| Exceção antes das guardas | 2 | 1 | 0 |
| Exceção após as guardas | 2 | 1 | 0 |

O terceiro destino permaneceu intacto nas três interrupções. A exceção encerrou o percurso. O primeiro destino não foi revertido. A réplica propaga a exceção no lugar das caixas de diálogo. Não se comprovou compensação de escrita parcial.

## Reversão e limites

A aplicação do manifesto PT-A05.3 e a reversão por backup recuperaram todos os bytes do original. A imagem de laboratório não é um patch instalável. O [script x86](../tools/a05_x86.ps1) remove as imagens temporárias ao terminar. Os [testes de escopo](../tests/test_a054.py) limitam as mudanças e verificam as contraprovas.

| Réplica | SHA-256 |
|---|---|
| Instrumentada | 01b0e19da075334c82dc74b099133c0c663dd460332406116915c9e7cbf7b9f7 |
| Sem isolamento | b0316a5bbd893a6e28fc0848e114cbea3a6ff2d635c97e4f8f11be976c67b8fc |
| Sequência | 3172b7a9c1011844dcfbc2467e7040286c317a07cd2180e99fec5cc26bf332c4 |

A homologação cobre a ausência de tentativas de escrita de contrato e empréstimo pelo caminho observado. Não demonstra estabilidade de uma origem real em mudança, ausência de aliases nativos, segurança das demais rotas do salvamento nem persistência em partida 52395. Não combinar com outro patch sem teste próprio.
