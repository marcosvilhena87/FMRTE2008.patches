# Fase 02.1 · Auditoria do PT-A05

**Decisão** — manter o piloto offline. A auditoria não alterou o manifesto nem a imagem produzida na Fase 02. Há dois limites concretos. A origem pode mudar entre destinos e o trecho de preparação aceita a própria origem como destino. Antes de liberar a clonagem, validar a seleção e interromper o lote se a identidade ou os valores relevantes da origem mudarem.

## Evidência local

Foram executados 38 testes com FMRTE_EXE definido. A [segunda leitura da receita](../tests/test_a05_auditoria.py) não importa o modelo de objetos nem as constantes do teste anterior. Usa o aplicador e o leitor PE comuns. Os [testes de sequência](../tests/test_a05.py) usam o interpretador parcial da Fase 02. Nenhum deles simula o jogo inteiro.

| Verificação | Resultado e alcance |
|---|---|
| Integridade | SHA-256 do piloto 854aba4f34f111a3ab3bc52f7501c7b5f359336ca55eeb33a49b7f3282262d7e. Só 85 bytes em quatro intervalos de 1085. |
| Retorno ao original | Inversão das quatro janelas usando os trechos do original e reversão normal por backup produziram igualdade integral. SHA-256 e7ba25394eb1f69fc73814a4cbe198a45a5681670f7472a07d9ba9f2a0b3fb07. |
| Imagem corrompida | Alterações isoladas no início, em 1085/0057, em 1085/0304 e no último byte impediram a reversão sem criar saída. Backup divergente também foi recusado. |
| Contratos | Nas 64 combinações simuladas de vínculos, 128 preparações de destino não acionaram as duas chamadas virtuais contratuais. O controle com o original reproduziu os reenvios. |
| Releitura | Com o mesmo currentP, o valor simbólico 2000 no primeiro destino passou a 9001 no segundo após alteração da base simulada. Trocar o contrato e remover o empréstimo não restabeleceu os envios. |
| Falha e retomada | A ausência de um destino gerou erro no construtor simulado. Uma nova preparação válida conseguiu reler a origem. A continuação foi iniciada pelo teste. Não se comprovou retomada automática do evento nem compensação de gravações anteriores. |
| Autoclonagem | Ao fornecer a origem como destino, o modelo continuou apontando para ela. A05 não resolve A03. Não há prova de que a interface permita toda entrada sintética. |

## As 15 exclusões

O segundo decodificador lê o switch em 0127, segue os 15 destinos, confere as saídas para 02E0 e resolve os acessores por seus corpos CIL. Cada atribuição deve ler V2 e escrever o campo correspondente em V3. O resultado foi comparado com a especificação por índice e combinado para as 32.768 máscaras. A enumeração é simbólica. Não representa 32.768 execuções no CLR.

| Índice | Grupo | Campo de destino (RID decimal) |
|---:|---|---|
| 0 | Nome e sobrenome | 725, 726 |
| 1 | Nome comum | 727 |
| 2 | País | 730, 728 |
| 3 | Nascimento | Information 717, 718 |
| 4 | Personalidade | 738 |
| 5 | Atributos | 742 |
| 6 | Posições | 741 |
| 7 | Valor | Information 715 |
| 8 | Preço pedido | Information 716 |
| 9 | Jogos pela seleção | Information 719 |
| 10 | Gols pela seleção | Information 720 |
| 11 | Jogos de base | Information 721 |
| 12 | Gols de base | Information 722 |
| 13 | Altura | Information 713 |
| 14 | Peso | Information 712 |

Nenhuma das 18 atribuições repõe Contract (739) ou Loan (740). Essa conclusão cobre o modelo antes de savePlayer. Não certifica os demais gravadores, a persistência real ou a integridade clínica.

## CLR x86 · evidência pendente

O [fluxo Windows](../.github/workflows/a05-x86.yml) aceita execução manual e mudanças nos testes do piloto. O [verificador](../tools/a05_x86.ps1) exige PowerShell de 32 bits com CLR 4 e Python no PATH. Ele confere os hashes, resolve o token 0x0600043D, exige corpo de 940 bytes e três cláusulas e solicita compilação JIT das três imagens. Não chama btnClone_Click, não abre o editor e não inicia o FM.

Na raiz, com a variável FMRTE_EXE apontando para o original, use Windows PowerShell 5.1 em Windows x64.

```powershell
python -m unittest discover -s tests -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File .\tools\a05_x86.ps1 -Original $env:FMRTE_EXE
```

Exigir três registros JIT_OK na ordem original, piloto, restaurado. A publicação do fluxo não comprova execução. Mesmo com JIT aprovado, ainda é necessário executar o evento em réplica CLR x86 isolada, registrar as chamadas reais de 357 e 364 e testar falhas de leitura e escrita antes de considerar uma partida descartável na 52395.

Na [Fase 02.2](fase02-2.md) o verificador x86 passou a usar a receita v6 e uma réplica privada. Para reproduzir especificamente a v5, consultar a revisão 8146eb0.
