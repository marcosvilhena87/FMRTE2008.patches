# Fase 02.2 · Piloto PT-A05.2 e controle de lote

**Aprovação restrita aos testes offline.** O piloto ainda chama o salvamento real. Não abrir com uma partida. A réplica é uma imagem distinta, gerada temporariamente. Não há evidência de execução CLR x86 nesta revisão.

## Alteração no editor

A [receita v6](../patches/PT-A05.2-lab.json) parte diretamente do original. A v5 permanece disponível. O leitor independente de FM2008.mapping comparou os 1.421 métodos. Somente o RID 1085 mudou, tanto no piloto como na réplica. A janela do piloto vai de IL 0024 a 00FB. Foram alterados 188 bytes sem mudança de tamanho. A restauração por backup reproduziu a entrada byte a byte.

| Condição | Resultado no trecho interpretado |
|---|---|
| Índice negativo ou igual ao índice de origem | Veto antes de 780 |
| Ponteiro nulo ou igual ao da origem | Veto antes dos construtores |
| IDs de origem e destino iguais | Veto antes do redirecionamento |
| ID relido diferente do ID em currentP | Veto antes da gravação |
| Dois destinos válidos | Instâncias novas, V3 redirecionado e campos 739 e 740 nulos |

Os seis vetos convergem em IL 0026 (ldnull e throw). No piloto isso gera NullReferenceException e usa o tratamento genérico original. Não há diagnóstico específico na interface. Uma falha lançada interrompe o evento. Uma falha nativa silenciosa de M02 ou M03 pode passar despercebida. Não há reversão de destinos anteriores. Uma lista vazia ainda pode alcançar a mensagem de sucesso. O limite superior do índice, a seleção na interface anterior a 1085 e a validade completa dos ponteiros não foram resolvidos.

O piloto usa V1 diretamente ao redirecionar o ponteiro. Por espaço, deixou de copiar Relations do destino em V3. O RID 749 não consulta esse campo e os 15 casos de exclusão não o alteram. O efeito dessa diferença fora do trecho analisado ainda requer ensaio. Não há combinação com PT-P07.

## Estabilidade e falhas

O piloto verifica identidade, mas ainda relê atributos mutáveis. O [controlador de laboratório](../tools/a052_lote.py) usa uma fotografia inicial e cópias privadas. Confere seleção, duplicidade de IDs e ponteiros, origem e destinos antes de preparar e antes de confirmar. Após a confirmação compara origem, identidade e vínculos do destino. Registra os confirmados, interrompe no primeiro erro e marca como incerto o destino cuja confirmação começou sem verificação final. Não tenta gravar dados antigos sobre alterações concorrentes.

Esse controlador não está incorporado ao binário. Os testes utilizam fichas sintéticas. A garantia cobre somente os campos fornecidos pelo leitor do ensaio. Mesmo uma releitura imediatamente anterior à gravação não garante atomicidade.

## Evidências

- 45 testes locais passaram com FMRTE_EXE. O interpretador parcial leu os desvios da v6 e as guardas contratuais de 749. O teste das exclusões conferiu novamente as 18 atribuições. Não houve execução do jogo.
- Os testes de lote cobrem seleção inválida, destinos consecutivos, mudança na origem, exceção intermediária, confirmação parcial e alteração contratual. A recuperação do arquivo executável não reverte uma partida.
- SHA-256 do piloto `39ba85b58e3dfcf9823bdd7e6302f7863ef29c5cbd12b1a7e8320297b2503d77`.
- SHA-256 da réplica `758f41ab13b99efe6dab60142f6f3dc7b948d5bee6e28b1f511c43810d3a6cdf`.

## Ensaio pendente no Windows

O [fluxo](../.github/workflows/a05-x86.yml) foi publicado. O [script](../tools/a05_x86.ps1) exige CLR 4 x86 e Python no PATH. Na raiz do projeto em Windows x64, com FMRTE_EXE definido conforme o README:

```powershell
python -m unittest discover -s tests -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File tools/a05_x86.ps1 -Original $env:FMRTE_EXE
```

Exigir três JIT_OK e RID1085_REPLICA_OK x86 22. A [réplica](../tools/a052_x86.cs) invoca o evento com controles privados, chave sintética no lugar da consulta 780, destino em sender e cópia descartável em currentP. Ela omite a chamada 749 e os diálogos. Ensaios previstos: cinco vetos, nenhuma exclusão, todas e 15 individuais. Nessa configuração os 15 casos exercitam o evento, mas somente o peso recebe verificação de valor específica. A comparação de ID da origem relida depende dos testes do piloto, pois a réplica reutiliza a mesma cópia. Essas restrições impedem extrapolar o resultado para gravações reais.

Atualização da [Fase 02.3](fase02-3.md) — os 22 casos da réplica v6 foram confirmados no CLR x86. As limitações relativas à gravação real permanecem.
