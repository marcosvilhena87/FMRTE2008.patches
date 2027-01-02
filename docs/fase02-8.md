# Fase 02.8 · Escrita seletiva no laboratório

**PT-A06-peso-lab (v10)** é uma réplica descartável com banco sintético. A v9 continua sendo o piloto de referência. A v10 não implementa a clonagem geral nem deve ser iniciada como editor. Não há acesso a partida no ensaio.

## Caminho original

A leitura do CIL identificou seis chamadores de 749. Uma troca global do salvamento por um campo atingiria também os outros cinco. Por isso o experimento substitui 749 exclusivamente na réplica e mantém a receita anterior intacta.

| RID chamador | IL da chamada |
|---|---|
| 20 | 001C |
| 423 | 0156 |
| 1085 | 0304 |
| 1144 | 0085 |
| 1145 | 0085 |
| 1146 | 013F |

* **A06**. Em 749, IL 002F e 0057 carregam suspensão e lesão antes das chamadas a 605. A seguir vêm personalidade (673), informações (716), posições (845), atributos (959), vínculos e identidade. No controle da fase anterior com os dois caminhos clínicos ativos e vínculos isolados, eram 2 + 8 + 20 + 25 + 54 + 4 = 113 tentativas por destino, mesmo com todas as exclusões. Selecionar o valor do destino ainda o reenvia.
* **M03**. 602–605 devolvem contagens de 8, 4, 2 e 1 byte esperadas pelos respectivos consumidores. 1412 solicita o comprimento do vetor menos um, 1413 solicita o comprimento inteiro. Ambos descartam o retorno de 1418. Os 262 descartes de contagem da Fase 01 continuam fora do escopo de uma alteração global. A réplica injeta o resultado no lugar da API, converte falso em −1 e transmite a contagem em caso de sucesso. Só o caminho de 2 bytes exige largura exata de ponta a ponta neste ensaio.
* **M05**. O peso é o campo 712, com acesso por 692/693. O par leitura/gravação 715/716 usa o deslocamento 764 em IL 020E/02B3 e 1293 em 004B/005A para o outro perfil. Testou-se somente o primeiro. Usar o mesmo deslocamento nos dois perfis não está autorizado pelo mapeamento.

## Decisão e falhas

O [gerador](../tools/a058.py) reutiliza a pré-validação do lote e a origem privada da v9. No evento 1085 a lista de campos possíveis contém apenas peso. A opção 14 marcada ou peso igual elimina a chamada. Se houver diferença, 598 relê o endereço do destino e exige o valor observado na carga. O RID 749 envia somente o peso via 604, verifica a contagem de dois bytes e relê o valor. O campo 870 da réplica registra o último endereço confirmado. Não há chamadas clínicas, contratuais ou de salvamento em massa nesse corpo.

Os erros sobem por exceção ao hospedeiro. O banco admite que uma tentativa com erro já tenha alterado o valor. A interrupção evita novas tentativas. Não há compensação automática, diagnóstico individual na interface ou garantia de atomicidade. Uma leitura concorrente após a comparação continua possível. A simulação não valida o retorno de uma leitura nativa nem a rotina real de abertura e fechamento de handles.

## Perímetro e reversão

A comparação por CILReader nas 1.421 definições identificou 17 corpos distintos do original, incluindo a instrumentação herdada. São 2.135 bytes diferentes do original. Frente à réplica v9 de exceções, há 804 diferenças distribuídas entre 598 (50), 604 (40), 749 (262), 1085 (400), 1412 (27) e 1413 (25). O escopo funcional foi limitado a um campo. O tamanho da réplica inclui a substituição dos serviços e não representa o custo mínimo de um patch de produção.

Os [testes](../tests/test_a058.py) comparam o exterior dos seis corpos, verificam a ausência de chamadas indevidas e recuperam o original byte a byte. Backup alterado é recusado. A reversão restaura o arquivo, sem reverter efeitos de gravações. O [manifesto](../patches/PT-A06-peso-lab.json) fixa os hashes de entrada e saída.

~~~powershell
py -3 -m unittest discover -s tests -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File tools/a05_x86.ps1 -Original $env:FMRTE_EXE
~~~

## Resultados no CLR 4 x86

A [execução no Windows](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53232662823/job/164849137978) passou em 72 testes Python. O [hospedeiro](../tools/a058_x86.cs) conferiu 20 combinações de retorno nos dois métodos e 29 lotes com três destinos, uma carga de origem por lote e comparação integral das 512 posições do banco simulado.

| Cenário | Observação |
|---|---|
| 15 itens marcados ou peso excluído | Zero tentativas |
| Peso autorizado e diferente nos três | Três tentativas, uma por destino |
| Primeiro peso igual | Duas tentativas |
| Retorno falso com 2 bytes, ou verdadeiro com 0, 1 ou 3 | Interrupção na primeira tentativa, nenhuma confirmação |
| Releitura divergente | Interrupção na primeira tentativa, nenhuma confirmação |
| Conflito no primeiro, segundo ou terceiro | Respectivamente 0, 1 ou 2 confirmações, sem envio ao destino em conflito |

O ensaio não cobre o jogador-técnico, a gravação dos outros grupos, persistência em save ou a interface após erro. Para avançar, isolar o chamador 1085 dos demais, validar os dois perfis e repetir os controles de autorização, largura e releitura por campo antes de qualquer partida.
