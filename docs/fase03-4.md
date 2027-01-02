# Fase 03.4 — Contratos e empréstimos na clonagem

**Decisão de laboratório.** O [manifesto v17](../patches/PT-M03-A05-lab.json) recebe o original de 649.728 bytes. O [gerador](../tools/a05_integrado.py) reconstrói e autentica a base M03, que incorpora M01 e M02, e verifica a janela de 1085 antes de inserir o clique. Não aplicar sobre outro piloto.

## Origem do defeito

No clique original, redirecionar os ponteiros do jogador e copiar Relations não elimina as referências de contrato e empréstimo da origem. IL_0304 chama 749. Em 749, o campo 740 passa pela guarda de empréstimo e o 739 pela de contrato. Ambos os despachos virtuais usam o token de 357. O empréstimo seleciona a implementação 364. São seis tentativas para LOAN e doze para FULL. O risco inclui reenviar dados aos endereços ligados à origem. Essa sequência por si só não demonstra que o destino recebe um novo vínculo.

A [matriz](../matriz/a05-integrado.csv) identifica as posições IL. Uma alteração global de 749 afetaria também as edições diretas. Por isso, 749, 357 e 364 conservam integralmente os corpos originais. Seus acessos continuam sujeitos aos serviços validados em [M03](fase03-3.md).

## Escolha do clique

A [v7](fase02-3.md) restaurou Relations, mas a seleção por destino deixava espaço para falha tardia. A [v9](fase02-7.md) pré-valida o lote, preserva as mensagens de erro e mantém os 441 bytes das opções no lugar original. O piloto reaproveita essa janela de 1085. O restante da imagem vem da base M03. A v13 de escrita seletiva não integra esta receita.

1. Resolver e reler a origem em objeto privado. Conferir endereço e ID com a ficha da tela.
2. Validar todos os destinos antes da primeira gravação, inclusive autoclonagem e duplicidade por endereço ou ID.
3. Limpar somente 739 e 740 da cópia de trabalho após validar o lote. Os objetos da tela e dos destinos conservam suas referências.
4. Redirecionar os ponteiros, assumir Relations do destino atual e aplicar as 15 opções antes de 749. Um novo clique cria outro lote.

O leitor CIL independente comparou 1.421 definições. Frente ao M03, somente 1085 mudou, com 510 posições diferentes e tamanho mantido em 650.752 bytes. Frente ao original são 27 métodos diferentes. Os [testes](../tests/test_a05_integrado.py) verificam o exterior da janela, os gravadores, a recusa de sobreposição e a restauração integral com o backup autenticado.

## Alcance do ensaio

O [hospedeiro CLR 4 x86](../tools/a05_integrado_x86.cs) compila o piloto e usa [réplicas privadas](../tools/a05_integrado_lab.py) para os cliques. Abertura e fechamento usam o processo de teste. Leituras e gravações de dados são sintéticas. Não há partida nem acesso à memória do FM. Os corpos de 749, 357 e 364 permanecem integrais nas réplicas. O observador substitui mensagens modais por captura do lote e propagação da exceção. A contraprova remove exclusivamente as duas limpezas de referência.

O ensaio conta pedidos, não bytes persistidos. Cada destino ainda aciona 113 gravações não contratuais. A preservação clínica, o endereçamento de jogador-técnico, a concorrência, a compensação de gravações anteriores e a apresentação de erros na interface integrada permanecem fora da homologação. Reverter o executável não desfaz alterações em uma partida.

## Resultados no Windows

A [execução do commit f3ce370](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53334050662) aprovou 149 testes e os ensaios x86. O primeiro ensaio havia perdido a origem da exceção ao relançá-la. A réplica corrigida usa rethrow e registrou falhas nos dois serviços de escrita.

| Caminho sintético | Pedidos | Parcela contratual |
|---|---:|---:|
| Edição direta sem vínculos | 113 | 0 |
| Edição direta com FULL | 125 | 12 |
| Edição direta com LOAN | 119 | 6 |
| Edição direta com ambos | 131 | 18 |
| Clique com dois destinos e isolamento | 226 | 0 |
| Mesmo lote sem as duas limpezas | 262 | 36 |

As 15 exclusões individuais, todas e nenhuma passaram. A inspeção ao fim dos cliques confirmou as referências distintas dos dois destinos, Relations do último destino na cópia e a ficha de origem preservada. Quatro lotes inválidos pararam sem envio. Falhas curtas nas tentativas 1, 113, 118 e 226 interromperam o fluxo exatamente na tentativa indicada. O clique seguinte completou 226 pedidos. A regressão separada da v9 conferiu 6.441 valores em 19 combinações.

Para repetir a partir da raiz com Python no PATH e FMRTE_EXE apontando para o original, use o Windows PowerShell 5.1 de 64 bits.

```powershell
python -m unittest discover -s tests -p test_a05_integrado.py -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File .\tools\a05_x86.ps1 -Original $env:FMRTE_EXE
```
