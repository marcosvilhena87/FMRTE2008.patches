# Fase 02.6 · A03 e A04 no Clone Center

**Piloto independente PT-A05.4 (v8), somente laboratório.** A proposta valida o lote antes de salvar e fixa uma leitura da origem por clique. O manifesto parte do editor original. A versão 7 e PT-P07 continuam separados. Não abrir o piloto em partida real.

## Funcionamento

1. Obter o tamanho da seleção e rejeitar lista vazia. Conferir o índice da origem com PlayersListSize, resolver seu ponteiro, comparar com currentP e carregar um novo Player. Exigir ID diferente de zero e igual ao da tela. As referências Contract e Loan são zeradas nessa instância privada.
2. Para cada chave verificar o intervalo por comparação sem sinal, excluir o índice da origem, rejeitar ponteiro nulo ou igual ao da origem, carregar o destino e verificar o ID. Comparar ponteiro e ID com todos os destinos anteriores. A duplicidade de uma chave estável é detectada pela identidade resolvida. Não há conjunto separado de chaves. Custo quadrático em comparações e linear em objetos retidos.
3. Só após a última aprovação, redirecionar os ponteiros da cópia de trabalho, preservar Relations do destino e aplicar as 15 opções. O bloco de seleção switch e suas 18 atribuições são os mesmos do original. Chamar 749 uma vez por destino. Não há nova leitura da origem entre destinos.
4. Uma nova operação captura uma nova origem. Esta política admite uma atualização entre cliques. Não detecta toda mudança concorrente e não garante uma leitura atômica durante a construção da ficha. A estabilização pressupõe que a seleção e as exclusões permaneçam constantes enquanto o evento síncrono é executado.

## Extensão da intervenção

O [gerador](../tools/a056.py) substitui os enumeradores por índices e reaproveita a assinatura local, inclusive o vetor object[] de V11. A comparação independente de 1.421 métodos encontrou mudanças somente em 1085. O código cresceu de 940 para 987 bytes. Uma cláusula de captura substitui as três cláusulas originais. Os dois blocos finally de liberação dos enumeradores perderam a função. O manipulador mantém o aviso de sucesso original e o aviso genérico de erro, mas perde a segunda caixa com os detalhes da exceção. Essa perda deve ser revista antes de liberar.

| Medida | v7 | v8 |
|---|---:|---:|
| Bytes diferentes do original | 212 | 912 |
| Tamanho do executável | 649.728 | 649.728 |
| Código alinhado e tabela de exceções | 1.016 | 1.016 |

A v8 é uma alteração maior dentro de um único método. A revisão não demonstrou um limite mínimo de bytes. Cabeçalho de código, alinhamento e tabela de exceções foram incluídos na verificação. O [teste de estrutura](../tests/test_a056.py) compara o exterior do intervalo, os blocos preservados e a restauração integral.

## Reversão e reprodução

O verificador conferiu os arquivos originais do editor e do jogo 52395 em pasta temporária. Aplicou a receita e restaurou o original byte a byte. A verificação não inicia processos. Com as variáveis apontando para os executáveis locais:

```powershell
py -3 -m tools.preparar_52395 $env:FMRTE_EXE $env:FM_52395_EXE --versao 8
py -3 -m unittest discover -s tests -v
```

- Piloto v8 — SHA-256 254a743d7d50a6237abec1b858af07a366e3d9f7145aa4f1d7d3df1af171cd67
- Réplica privada — SHA-256 01cb4366ebf144c979e1ed92bb8ac28451f636378de37720223ad5935561a34d

## Evidência no CLR x86

A [execução 14, tarefa de Windows](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53230841036/job/164843298042) confirmou 62 testes Python, JIT do piloto e 35 cenários privados na revisão 81e4260. A [réplica](../tools/a056_lab.py) compartilha os primeiros 941 bytes de instruções do método com o piloto, até o fim do laço. O hospedeiro substitui os diálogos e propaga exceções. As cargas são sintéticas e as gravações são registros em vetor privado. A contagem inclui resultados negativos esperados.

| Grupo | Casos | Resultado |
|---|---:|---|
| Lista vazia, limites, ponteiro nulo, autoclonagem, repetição e referências coincidentes | 10 | Zero tentativas, mesmo com elementos válidos antes do inválido |
| Origem fora do intervalo, ausente ou divergente por ponteiro ou ID | 5 | Zero tentativas |
| Nenhuma, todas e 15 exclusões individuais | 17 | Uma carga da origem por clique e três destinos por caso |
| Novo clique com leitura atualizada | 1 | Peso 15 na nova cópia e peso 10 no modelo inicial |
| Falha durante o segundo destino | 1 | 118 tentativas e interrupção antes do terceiro |
| Retorno zero | 1 | 339 tentativas sem exceção, reproduzindo M03 |

O [teste x86](../tools/a056_x86.cs) altera o valor de leitura disponível após a primeira carga. Verifica o peso de cada destino e a preservação de currentP, contrato, empréstimo e Relations da origem. A validação de valor não cobre individualmente todos os atributos. São 113 tentativas por alvo inclusive com todas as exclusões. Não afirmar que 113 valores foram modificados.

## Pendências para a 52395

- A validação é anterior à primeira gravação, mas não há trava do processo nem revalidação de referências nativas durante o salvamento. A listagem da tela e a própria origem podem ficar desatualizadas.
- A janela é inicializada com os 15 controles esperados pelo editor. O piloto não é uma solução para formulários incompletos ou inválidos.
- Os riscos A06, M03 e M05 persistem. Não há reversão de uma operação parcial em partida. Manter a escrita real bloqueada conforme a [matriz](../matriz/controle52395.csv).
