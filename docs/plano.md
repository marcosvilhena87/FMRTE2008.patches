# Plano de correções do editor original

**Prioridade atual** — [Fase 03](fase03.md). A [matriz dos oito P0](../matriz/fase03-p0.csv) rege os próximos ensaios. A ordem histórica de candidatos locais abaixo continua como registro da triagem inicial.

**Primeira decisão histórica** — manter PT-P07 isolado e começar por reproduzir A03 na build 52395. Uma seleção inválida pode ser recusada antes de iniciar a clonagem. Se a interface já impedir o caso, registrar a evidência e passar a H03.

## Base e escopo

A [matriz de decisão](../matriz/plano.csv) cruza por ID o [catálogo, a fila e as dependências da revisão 8cf2871](https://github.com/marcosvilhena87/FMRTE2008.patches.00/tree/8cf28712587faefb8d95b1582f22c2a01eb284d8/matriz). Os dois CSVs têm ordens diferentes. As 40 relações foram conferidas com a coluna antecedentes e formam um grafo sem ciclos. Uma relação indica onde testar interferência. Não exige instalar todos os antecessores.

Dos 82 itens, 23 são divergências, 46 riscos e 13 limitações. A fila herdada mede urgência de análise (8 P0, 31 P1, 32 P2 e 11 P3). A coluna decisão estima o trabalho adequado ao novo projeto. O estado de origem descreve apenas o acervo.

| Decisão | Itens | Condição para avançar |
|---|---:|---|
| Manter | 1 | Preservar PT-P07 e repetir a regressão se outro candidato tocar a gravação. |
| Local | 12 | Reproduzir e provar que a alteração cabe em uma rotina ou recurso isolado. |
| Piloto offline | 1 | Validar A05 em ambiente isolado antes da homologação. |
| Investigar | 36 | Resolver dúvida de layout, semântica ou alcance antes de propor escrita. |
| Sistêmico | 20 | Exigir proposta separada se não houver correção local que preserve os consumidores. |
| Adiar | 12 | Reabrir com uso demonstrado, requisito explícito ou prejuízo reproduzível. |

## Fase 1 · Oito P0

[Resultados e decisões por achado](fase01.md). A auditoria estática foi concluída. Os ensaios de falha e de partida abaixo permanecem como critérios de aceitação.

| Achados | Ensaio prioritário e limite |
|---|---|
| A05 | Em cópias descartáveis, distinguir contrato e empréstimo da origem e de dois destinos. Comparar referências e valores após cada operação. Se houver compartilhamento, bloquear o ensaio de escrita e isolar a causa. |
| M01, M02, M03 | Simular abertura negada, leitura curta versus zero válido e escrita parcial. Verificar retorno e contagem em cada consumidor relevante. Alterar a rotina comum pode mudar o comportamento de centenas de chamadas. |
| M05 | Modificar um campo, atualizar outro externamente e testar falha intermediária em réplica. Medir o que foi reenviado e o que mudou. Não prometer reversão global da partida. |
| H01, H02 | Primeiro identificar os subtipos aceitos pela guarda. Depois distinguir sobrenome e raiz clínica em P+48. Corrigir só a guarda pode tornar alcançável uma referência incorreta. |
| P02 | Comparar jogador comum e híbrido com nomes e países distintos. Confirmar a base de cada campo e a preservação dos vizinhos. Recusar uma solução que apenas suprima a edição válida. |

Os [ensaios M05 de Dorinel](https://github.com/marcosvilhena87/FMRTE2008.patches.00/blob/8cf28712587faefb8d95b1582f22c2a01eb284d8/docs/fase04-46-1.md) cobrem casos protegidos. Os [87 ciclos do Clone Center](https://github.com/marcosvilhena87/FMRTE2008.patches.00/blob/8cf28712587faefb8d95b1582f22c2a01eb284d8/docs/fase04-49-1.md) ocorreram em réplica privada. Nenhum desses resultados autoriza generalizar a segurança da clonagem. A06 requer separar reenvio de mudança efetiva nos 15 grupos. Manter os manifestos experimentais de H01, H02 e P02 na origem.

## Fase 2 · Candidatos locais em ordem de ensaio

Cada linha representa uma proposta independente. Ensaios de interface podem avançar enquanto os P0 seguem em análise. Suspender qualquer gravação que dependa de um risco ainda sem controle.

| Ordem | ID | Menor intervenção a testar | Controle obrigatório |
|---:|---|---|---|
| 1 | A03 | Recusar índice inválido e a própria origem antes de consultar o destino. | Seleção vazia, origem, último destino válido e segunda operação A04. |
| 2 | H03 | Conservar a contagem inicial durante a alternância nos RIDs 718 e 720. | Remarcar antes de confirmar, cancelar e confirmar remoção intencional. Não alterar ponteiros clínicos. |
| 3 | K05 | Validar apenas campos aplicáveis ao contrato ativo. | Oculto inválido, visível inválido e válido. Conferir que K01 não muda. |
| 4 | F04 | Incluir o último idioma válido no RID 66 após excluir sentinela. | Listas vazia, unitária e reordenada. |
| 5 | F03 | Adiar a troca de moeda até validar idioma. | Com F04 controlado, cancelar e reiniciar. Verificar F01. |
| 6 | Q03 | Reconhecer terminador UTF-16 alinhado no RID 594. | Nome acentuado, zero entre unidades, entrada truncada e limite M07. |
| 7 | S01 | Exibir apenas processos elegíveis. | Nenhum, um e dois jogos com outros processos abertos. |
| 8 | S07 | Restaurar a janela antes de ativá-la pela bandeja. | Minimizada, maximizada e já aberta, sempre com uma instância. |
| 9 | Q08 | Separar guarda de seleção e deduplicação em ensaios distintos. | Controlar Q01 e Q09, repetir busca vazia e selecionar último resultado. |
| 10 | Q10 | Tratar erro e cancelamento antes de contabilizar êxito. | Controlar Q11 e concluir nova consulta após falha. |
| 11 | F05 | Preservar legenda quando a chave 6019 vier vazia. | Inglês e português, sem alterar relações. |
| 12 | Q07 | Corrigir somente a legenda da pesquisa de técnicos. | Verificar consumidores das chaves 3015 e 3016 e manter pesquisa de clubes. |

## Fase 3 · Reavaliar os demais por evidência

- **Dados** — para B04, L03 e L04, medir largura e preservar vizinhos. Resolver L01, L02 e L07 antes das duas colunas de gols. Para B06 e P09, comparar todos os bits em ida e volta. Em P06, incluir valores que não sejam múltiplos da escala.
- **Identidade** — resolver C01 antes de C02, N01 antes de N02 e N03, B03 antes de A02 e R01 antes de R02. Sem prova de subtipo e limite, manter somente a observação.
- **Sessão e persistência** — testar S02 → S05 → Q09, S03 e S09 → S08, F02 e F03 → F01. Recusar mudanças que ocultem falhas ou exijam substituir o ciclo de vida inteiro.
- **Itens adiados** — consultar o teste individual da matriz quando surgir evidência nova. Não incluir traduções gerais, recursos novos, instrumentação permanente ou rotinas sem consumidor comprovado.

## Critérios de entrega e reversão

1. Registrar ID, build, imagem original, RID e posição CIL ou recurso, causa, controle positivo e reprodução. Arquivar como não reproduzido se faltar prova.
2. Começar no original reconhecido. Reutilizar verificador, aplicador e um teste específico. Para o aplicador atual, exigir instruções compatíveis de mesmo tamanho e hashes fixos. Se for necessário ampliar o método ou editar recursos fora do formato, suspender e justificar separadamente.
3. Simular, aplicar em cópia e conferir a lista exata de bytes modificados. Testar entrada divergente, destino existente e backup inválido. Validar original, corrigido e restaurado com o mesmo cenário. Exigir igualdade byte a byte após reversão.
4. Em Windows, usar partidas descartáveis equivalentes. Conferir primeira gravação, repetição, vizinhos, recarga e reabertura. Para alterações só de interface, conferir ausência de escrita. Uma segunda gravação pode mascarar a inversão de P07.
5. Publicar apenas manifesto, teste, ficha curta e resultado por build. Validar 52395 primeiro. Repetir separadamente em 44497, 48774 e 52512. Uma combinação com P07 requer manifesto próprio sobre o original, revisão de conflitos e regressão conjunta.
6. Se houver divergência, interromper, restaurar o executável conforme o [README](../README.md) e descartar a partida de teste. O backup do executável não recupera dados gravados pelo jogo.

## Atualização da Fase 02

A05 passou da investigação inicial ao [piloto offline](fase02.md). A classificação de origem permanece histórica. A liberação depende de teste CLR x86 e da preservação em partida. Manter A03, A04, A06 e M05 em avaliação independente.

### Fase 02.2 · A03 e A05

[Guardas de autoclonagem e controle externo do lote](fase02-2.md). A03 tem cobertura parcial em 1085. A05 continua experimental. A estabilidade integral da origem e a confirmação de gravações no editor permanecem abertas.

### Fase 02.3 · Homologação isolada

[Provas e limites](fase02-3.md). Réplicas v6 e v7 aprovadas no CLR x86. A v7 restaura o vínculo de Relations do destino. Falta comprovar estabilidade de valores e tratamento de falhas no caminho de gravação real.

### Fase 02.4 · A05 e M03

O [ensaio contratual](fase02-4.md) cobre os RIDs 1085, 749, 357 e 364 em réplica. Tratar como pendência independente a perda do retorno em 602–605. A conclusão do manipulador não garante a transferência dos bytes.

### Fase 02.5 · Ordem de intervenção

A [auditoria](fase02-5.md) recomenda validar o lote inteiro em A03 antes da primeira gravação, separar autorização e valor em A06/M05, tratar retornos curtos em M03 e verificar estabilidade em A04. A checagem dos arquivos 52395 foi concluída. A [matriz](../matriz/controle52395.csv) registra as condições ainda pendentes.

### Fase 02.6 · PT-A05.4

A [v8](fase02-6.md) antecipa a validação A03 e usa uma leitura privada por operação para A04. A avaliação da estabilidade em partida segue aberta. Permanecem prioritários o reenvio indiscriminado (A06 e M05), a falha silenciosa (M03) e a preservação dos diagnósticos de erro.

### Fase 02.7 · PT-A05.5

A [auditoria](fase02-7.md) recuperou o diagnóstico e manteve o bloco de opções na posição original. Antes da partida, investigar como evitar envios indevidos (A06/M05), detectar escritas incompletas (M03) e distinguir falha parcial de sucesso.

### Fase 02.8 · A06, M03 e M05

A [réplica de peso](fase02-8.md) valida um campo de dois bytes. As próximas verificações abrangem isolamento dos demais chamadores de 749, perfil híbrido, falhas de leitura e extensão da autorização por campo. A partida permanece bloqueada.

### Fase 02.9 · Isolamento e leitura

A [auditoria da v10](fase02-9.md) identifica o impacto global de alterar 749. A v11 separa a política no hospedeiro. Permanecem pendentes a identificação automática do tipo, as leituras reais verificadas, a integração da seleção com a interface e a validação dos cinco fluxos externos.

### Fase 02.10 · Identificação e leituras

A [v12](fase02-10.md) elimina a injeção do tipo na carga sintética e testa leituras incompletas. A etapa de integração precisa unir a detecção à política seletiva sem pressupor que a réplica mínima já carrega todos os grupos. Validar a origem do vetor, o tipo na interface, o ciclo dos handles e os cinco fluxos externos antes de liberar a gravação.

### Fase 02.11 · Integração do clique

A [v13](fase02-11.md) executa a política seletiva no hospedeiro durante o evento 1085. A auditoria seguinte deve verificar a entrega temporária, os rótulos traduzidos, a recuperação após falha parcial e os cinco chamadores externos. Antes de gravar em jogo é necessário confirmar os endereços de cada campo e a integração na janela completa.

### Fase 02.12 · Painel e cinco chamadores

A [auditoria](fase02-12.md) reproduz A01 nos RIDs 1144–1146 e registra as divergências P02 e P07. Manter os três comandos fora da alteração de clonagem. Antes de escrever em partida, validar em leitura as raízes indiretas e os destinos, integrar a entrega sem o adaptador temporário e comprovar recuperação em condições reais.

### Fase 02.13 · Dupla leitura conferida

O [relatório recebido](fase02-13.md) cobre os 100 campos por perfil na mesma sessão. A [02.13.1](fase02-13-1.md) resolveu o vínculo do híbrido. A [02.13.6](fase02-13-6.md) confirmou a reversão em memória e a [02.14](fase02-14.md) confirmou a persistência. A [02.15](fase02-15.md) encerrou a investigação experimental com ressalvas.
