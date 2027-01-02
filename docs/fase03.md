# Fase 03 · Revisão e prioridade dos oito P0

**Decisão de planejamento.** Começar pelo controle de abertura M01 em réplica. Conservar PT-P07 independente e as nove receitas de clonagem em laboratório. Nenhum novo binário foi produzido. A [matriz de prioridades](../matriz/fase03-p0.csv) complementa a [triagem dos 82 achados](../matriz/plano.csv). Os três críticos A05, H02 e P02 continuam críticos. A ordem de ensaio considera o alcance de uma falha e os pré-requisitos para distinguir falha de dado válido.

## O que a Fase 02 resolveu

A [auditoria final](fase02-15.md) confirmou no par Igor → Dorinel o peso persistente na 52395, inclusive a volta a 72 kg. A escrita usou o hospedeiro externo. Igor não tinha contrato ou empréstimo. O destino tinha um FULL e nenhum LOAN. Não há prova de clonagem pelo editor com uma origem contratada e dois destinos. Os 53 controles da [grade](../matriz/controle52395.csv) continuam separados por ambiente.

| Pendência | Controles | Encaminhamento |
|---|---|---|
| Origem, dois destinos, Relations, FULL e LOAN | 01–04, 08–09 | 03.4, incluindo A03 e A04, com um destino comum e outro híbrido |
| Abertura, leitura, escrita e falhas intermediárias | 06–07, 12, 20, 25, 37–45 | 03.1–03.3, depois 03.7 para o fluxo de salvamento |
| Interface completa e perfil sem adaptador | 14, 18, 21–24 | 03.4 e 03.8. Manter A01 separado nos comandos coletivos |
| Raízes e guardas clínicas | 02, 32, 52 | 03.5 e 03.6. Manter H03 como teste de alternância |
| Peso e persistência | 10, 46–52 | Usar como controle de regressão para o piloto do editor, sem extrapolar para outros campos |

## Confronto com o editor original

SHA-256 e7ba25394eb1f69fc73814a4cbe198a45a5681670f7472a07d9ba9f2a0b3fb07. O verificador confirmou as [29 referências](../matriz/p0.csv) em 28 posições. A posição 747/01E2 pertence a H02 e P02. O [inventário de chamadas](../matriz/fase03-chamadas.csv) registra **339 instruções** call ou callvirt para os dez alvos selecionados. A comparação independente com as listagens de FMRTE2008.mapping coincidiu em chamador, IL, alvo e opcode nas 339 posições. A coluna achado identifica o controle principal de cada rota. São posições estáticas, sem medida de frequência ou impacto observado em jogo.

| Destinos | Locais | Consequência |
|---|---:|---|
| 1409 e 1410 | 21 + 21 | Os mesmos 21 métodos abrem e fecham. A simetria não assegura fechamento em todos os desvios |
| 1411 | 22 | Dezesseis métodos leitores. 1344, 1346 e 1348 têm três leituras cada |
| 1412 e 1413 | 1 + 6 | 605 usa 1412. 602–604 usam 1413. O RID 1394 também chama 1413 diretamente em 005F, 00B1 e 0103 |
| 602–605 | 262 | As 3, 33, 51 e 175 chamadas descartam a contagem imediatamente |
| 749 | 6 | Isolar 1085. Preservar 20, 423 e 1144–1146 |

## Sequência proposta e limites de cada intervenção

A coluna requer_ensaio trata de evidências necessárias antes de avançar. A coluna interacoes mantém as relações históricas e os testes cruzados. Não é necessário empilhar receitas. A análise offline dos achados críticos pode continuar em paralelo.

1. **03.1 · M01.** Em 1409, IL_0014 chama 1415 e IL_0019 armazena o identificador no campo 1495. O corpo de 31 bytes termina em IL_001E sem desvio de rejeição. Primeiro medir o fluxo 598 → 1409 → 1411 → 1410 em réplica. Simular sucesso, negativa, repetição após negativa, sessão anterior válida e interrupção após abrir. Exigir zero operações na abertura inválida, nenhum identificador antigo reutilizado e exatamente um fechamento por abertura válida. Conferir os outros 20 consumidores antes de alterar o serviço comum. Não lançar exceção para chamadores sem tratamento. Se não couber uma guarda local segura, documentar o impedimento em vez de suprimir a chamada.
2. **03.2 · M02.** Validar indicador nativo e quantidade antes da conversão de 598 e 599. Recusar falso com contagem plena, parcial e nenhuma transferência. Aceitar zero numérico corretamente lido. Estender a exigência aos vetores, strings e leituras em sequência. Invalidar a carga parcial antes de permitir salvar.
3. **03.3 · M03.** Conferir 1412 e 1413 pela largura efetivamente pedida, inclusive a redução de um byte em 1412. Começar pelo caminho 604, testar também 1394 e interromper o lote sem falso êxito em 131 (M06). Não substituir 262 instruções pop em massa. O resultado precisa chegar à interface.
4. **03.4 · A05.** Restringir a intervenção a 1085, com referências 739 e 740 privadas e Relations do destino. Comparar o original e as v7 e v9 em laboratório sem instalar a instrumentação em jogo. Exigir zero envios contratuais na clonagem, edição contratual legítima fora dela, 15 exclusões, dois destinos, repetição, autoclonagem e falha intermediária. Não anular chamadas de 749 globalmente.
5. **03.5 · H02.** Distinguir O+48 da referência ao sobrenome P+48 em 747 e 749 antes da primeira leitura clínica. Recusar raiz ambígua ou de tipo inesperado. A interação histórica com H01 exige ensaio conjunto. A proteção da raiz vem primeiro porque ampliar a guarda poderia tornar o acesso inseguro alcançável.
6. **03.6 · H01.** Na 52395, confrontar as duas diferenças de 16 bytes em 754 com tipos reais e ambos os perfis. Ensaiar nenhuma condição, lesão, suspensão e ambas. Validar vetor, elementos e contagem, incluindo cancelar e remarcar. Não trocar os literais isoladamente nem generalizar para as outras builds.
7. **03.7 · M05.** Em Detalhes, começar pelo ano de nascimento no fluxo 423 → 749 → 716. O RID 423 chama set_AnoNasc em IL_0047 e savePlayer em IL_0156. Não chama o setter de peso 693. Usar peso e dia/mês como controles protegidos. Conferir valor carregado, valor editado e valor atual. Sem edição, zero envios. Em conflito, bloquear e recarregar. Preservar sessão, destinos e PT-P07. Considerar S06, A02, H03 e M06. A confirmação da 02.14 é o controle positivo externo.
8. **03.8 · P02.** Selecionar localmente a base de identidade sem mudar as constantes comuns. No híbrido, usar P+44, +48, +52 e +80. Testar cada referência separadamente, a rota 1233, os vizinhos deslocados em 236 bytes e a persistência nos dois perfis. Suprimir edições válidas reprova a proposta.

## Reversão e liberação

Para cada candidato, registrar o hash original, RID, posição IL, bytes anteriores e posteriores e invariantes de pilha, saltos e exceções. Recusar imagem desconhecida ou já alterada. Aplicar em cópia, comparar todos os bytes externos ao perímetro, conferir o resultado no CLR x86 e restaurar os 649.728 bytes com o backup verificado. Um teste negativo precisa reproduzir o problema no original. A cópia restaurada deve reproduzir o mesmo controle. Alterações de estado do jogo exigem ensaio descartável independente. Restaurar o editor não reverte o save.

## Reprodução

Com FMRTE_EXE apontando ao editor original, executar na raiz do projeto

```powershell
py -3 -m tools.auditar_p0 $env:FMRTE_EXE
py -3 -m tools.fase03 $env:FMRTE_EXE
py -3 -m unittest discover -s tests -v
```

O [verificador](../tools/fase03.py) lê o original e emite o inventário na saída padrão. Os [testes](../tests/test_fase03.py) comparam a matriz versionada, os pontos CIL, a ordem de ensaio e os controles. A execução local passou em 133 testes e omitiu dois específicos de Windows.

A [regressão Windows e CLR x86](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53243477892/job/164883928614) aprovou 135 testes Python e os ensaios CLR. O ajuste posterior do texto de M05 e a versão final das matrizes foram conferidos localmente.
