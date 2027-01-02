# Fase 03.6 — Reconhecimento de lesões e suspensões

**Decisão de laboratório.** A [v19](../patches/PT-H01-lab.json) reconhece as duas coleções com a proteção de [H02](fase03-5.md). A consulta clínica é somente leitura. A edição clínica e a persistência de tratamentos continuam pendentes. O veto ao salvamento do jogador-técnico permanece até P02.

## Evidência

No fm.exe 52395 com SHA-256 157f484be2ead4ab27006d1002c2c666a7228197b88b14c8d026e76f31b1d62d, o construtor em 0x00D21300 instala as tabelas em B+12, B+24 e B+36. A conferência da RTTI reproduziu as 62 tabelas e 175 entradas de hierarquia do [levantamento nativo](https://github.com/marcosvilhena87/FMRTE2008.patches.00/blob/main/docs/fase04-8-1.md). B é o bloco apontado por PLAYER+48. PERSON+48 continua reservado ao sobrenome. A terceira coleção contém registros de permanência no exterior.

| Coleção | RID 754, IL | Endereço original | Tabela nativa | Vetor | Contagem |
|---|---|---|---|---|---|
| Lesão | 037A | 0x015E9858 | 0x015E9848 | B+16 | B+20 |
| Suspensão | 0370 | 0x015E9894 | 0x015E9884 | B+28 | B+32 |

O excesso de 16 bytes nos dois endereços explica a falha de reconhecimento no RID 747. Os testes em IL_001D e IL_0044 leem as tabelas. Os campos 866 e 867 fornecem os comparandos. No RID 749 original, IL_001B e IL_0043 repetem as consultas antes de permitir dois envios por 605. Na contraprova sintética, o original deixou de reconhecer ambas as condições. Alterar apenas 866 e 867 permitiu reconhecê-las, mas também zerar as duas contagens sem remover os vetores. O [gerador](../tools/h01.py) preserva o inicializador 754 e usa os marcadores nativos localmente. Os inicializadores 755 e 756 também permanecem intactos.

## Verificações e limites

- O código reaproveita a validação de H02 e exige a tabela da coleção, contagem de 0 a 127, vetor presente se houver elementos e ponteiros alinhados. Uma reserva vazia pode conservar um vetor. Não são percorridas posições inativas.
- Cada posição ativa requer duas assinaturas de elemento, leitura do último byte do recorte de 25 ou 41 bytes e releitura do ponteiro. A [matriz](../matriz/h01.csv) fixa esses valores. Repetição de endereço dentro da mesma coleção é recusada. A busca por duplicidade tem custo quadrático e ainda não foi medida em partida.
- O piloto reconfere tabelas, vetores e contagens antes de publicar os dois bytes em 747. Os getters 717 e 719 indicam a presença de registros. Não determinam a vigência esportiva de cada condição. Não há bloqueio concorrente, prova da capacidade alocada ou validação semântica de cada byte.
- Os setters 718 e 720 zeram o valor local ao desmarcar. Remarcar não recompõe o valor. Uma releitura de 747 recupera as contagens observadas. O piloto não cria nem exclui registros. O RID 749 não envia os dois bytes nem o sobrenome. Continuam possíveis outros envios do jogador comum. A recusa híbrida ocorre em H02 antes da gravação.
- O leitor independente de CIL comparou 1.421 definições. Somente 747 e 749 diferem da v18. São 29 métodos diferentes do original. O arquivo passa de 653.824 para 655.360 bytes. O [teste de reversão](../tests/test_h01.py) recupera os 649.728 bytes do original pelo backup e recusa imagem truncada ou sobreposição à v18.

## Reprodução

O [ensaio CLR 4 x86](../tools/h01_x86.cs) usa a memória privada do processo de teste. Para a leitura positiva, a réplica de 747 dispensa a construção das entidades aninhadas e a resolução dos textos. O teste de salvamento usa a v19 com os objetos aninhados nulos. O [ensaio de clonagem](../tools/h01_lab.py) usa construtores sintéticos, suprime quatro gravadores aninhados e substitui janelas modais. Mantém a validação clínica e o clique com a proteção A05. Não equivale a homologação do fluxo completo na interface ou em uma partida.

Para repetir a partir da raiz com Python no PATH e FMRTE_EXE apontando para o original, use Windows PowerShell 5.1 de 64 bits.

```powershell
python -m unittest discover -s tests -p test_h01.py -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File .\tools\h01_x86.ps1 -Original $env:FMRTE_EXE
```

## Resultado no Windows

A [execução do commit e360703](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53335877937) aprovou os 156 testes e os ensaios CLR x86. Os quatro estados (nenhuma condição, lesão, suspensão e ambas) passaram nos dois perfis, inclusive após releitura. Cada coleção ativa continha dois elementos. Foram 80 chamadas recusadas em casos inválidos. No híbrido a recusa de 749 decorre do veto geral de H02. A presença dos marcadores de lesão e suspensão em 747 foi testada independentemente desse veto.

A réplica de clonagem interrompeu o lote com o segundo destino inválido antes de alterar o primeiro. A comparação inicial detectou um erro no ensaio que restaurava zero em vez das duas lesões originais. Após restaurar a contagem do próprio instantâneo, dois cliques consecutivos preservaram os três blocos de 2.048 bytes, exceto as três referências previstas nos destinos. Nenhuma partida foi aberta.
