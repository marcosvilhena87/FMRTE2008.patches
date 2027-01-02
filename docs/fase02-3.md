# Fase 02.3 · Auditoria comparativa do Clone Center

**Resultado** — os 22 cenários passaram nas duas réplicas do RID 1085. O piloto v7 restaura a referência Relations do destino. O teste isolado não chama savePlayer. Não liberar as imagens para partida.

## Evidência reproduzível

[Execução 6, tarefa jit, registro do Windows](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53228499655/job/164835722734) na [revisão 0533680](https://github.com/marcosvilhena87/FMRTE2008.patches/commit/053368001801bbf9acc5c737fc477587963de2a2). O log registra 48 testes Python, CLR 4.0.30319.42000 em processo de 32 bits, compilação JIT do original, v6, restaurado e v7, e os dois resultados RID1085_REPLICA_OK x86 22. A mesma suíte Python passou localmente. São duas execuções da mesma suíte.

| Casos por réplica | v6 | v7 |
|---|---:|---:|
| Índice negativo, chave zero que representa ponteiro nulo, índice igual, ponteiro igual e ID igual | 5/5 | 5/5 |
| Nenhuma opção e todas as opções | 2/2 | 2/2 |
| Cada uma das 15 exclusões isoladamente | 15/15 | 15/15 |

O [hospedeiro](../tools/a052_x86.cs) usa controles Windows privados. Confere as 18 atribuições das opções, contratos, empréstimos e Relations. O trabalho deve manter Relations da origem na v6 (controle da regressão) e receber a referência do destino na v7. Para um veto, as referências originais devem permanecer. A v6 usa uma exceção de referência nula, agora conferida quanto ao método. A réplica v7 exige InvalidOperationException e a mensagem específica do módulo. O piloto v7 mantém a falha genérica da v6 por limite de espaço.

## Intervenção e reversibilidade

A [receita v7](../patches/PT-A05.3-lab.json) parte do original. Troca a cópia da chave por unbox do par e leitura direta, guarda temporariamente currentP em V3 e mantém o ID esperado na pilha durante a criação da cópia. Recupera os quatro redirecionamentos e Relations diretamente dos blocos originais. O leitor independente de FM2008.mapping comparou os 1.421 métodos e detectou mudança apenas em 1085, tanto no piloto quanto na réplica. No piloto, a leitura e atribuição do campo 743 aparecem em 00F0 e 00F5.

| Imagem | Diferenças em bytes | SHA-256 |
|---|---:|---|
| Original e restaurada | 0 | e7ba25394eb1f69fc73814a4cbe198a45a5681670f7472a07d9ba9f2a0b3fb07 |
| Piloto v6 | 188 | 39ba85b58e3dfcf9823bdd7e6302f7863ef29c5cbd12b1a7e8320297b2503d77 |
| Piloto v7 | 212 | 7f1aaaea2e0e4b74b3edfcf730a6032e959099f9bd639ae3b686fb8b26a6b23d |
| Réplica v7 | 281 | 80db40efaed1085b948333a96d20b6ed291ee8a7bf0965be655ee3a08f7c2b1d |

A v7 custa 24 bytes adicionais frente à v6. A alteração cabe em 001E–00FB e preserva o tamanho de 940 bytes do método. O [teste independente](../tests/test_a053.py) confere igualdade fora da janela e restauração integral do arquivo por backup. A restauração não desfaz efeitos em partidas.

## A03, estabilidade e falhas

- Os cinco vetos são por destino. A réplica usa a chave como ponteiro e substitui as leituras externas. Uma chave zero não significa que o índice zero deva ser sempre proibido no jogo. Lista vazia, limite superior e repetição exigem verificação separada na interface.
- O piloto compara IDs e relê a origem. A réplica usa uma cópia já pronta. Ela não prova que os dados permanecem estáveis entre leituras reais. O [controle externo](../tools/a052_lote.py) compara a origem e todos os destinos, inclusive os já confirmados, antes e depois de cada intervenção. Ele preserva Relations e interrompe em divergência. Esse controle cresce quadraticamente com o número de jogadores e não faz parte do editor.
- Uma falha após o início da confirmação marca a etapa em curso como incerta. As confirmações anteriores são históricas e podem exigir reconferência. O controle não compensa automaticamente alterações concorrentes.
- A réplica omite a chamada 749, os diálogos e o acesso ao FM. Os testes Python interpretam as guardas contratuais separadamente. Permanecem pendentes a execução instrumentada de 749, 357 e 364, as falhas silenciosas M02/M03 e a persistência na 52395. O próximo ensaio deve observar os três gravadores em memória privada antes de qualquer uso em partida.
