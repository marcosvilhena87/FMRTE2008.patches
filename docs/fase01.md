# Fase 01 · Decisão sobre os oito P0

**Resultado** — três achados críticos (A05, P02, H02) e cinco de gravidade alta. Priorizar A05 em réplica. Nenhum P0 está pronto para distribuição. O aplicador v1 admite trocar constantes e campos estáticos compatíveis mantendo o opcode. Ele não introduz condições, recuperação de falhas ou controle de contexto. PT-P07 continua independente.

## Evidência e limites

- [FMRTE2008.mapping, revisão f0050e9](https://github.com/marcosvilhena87/FMRTE2008.mapping/tree/f0050e9a310cc3b7761701e8519fd10264a27f3e/inconsistencias) e [leitor CIL](https://github.com/marcosvilhena87/FM2008.mapping/tree/30cfda52f251362bbfb769260f285693df70558f). Reexecutadas as auditorias de layouts, operações e inconsistências. As instruções foram comparadas com o editor. A comparação nativa limita-se à build 52395.
- SHA-256 do editor `e7ba25394eb1f69fc73814a4cbe198a45a5681670f7472a07d9ba9f2a0b3fb07`. SHA-256 do jogo `157f484be2ead4ab27006d1002c2c666a7228197b88b14c8d026e76f31b1d62d`.
- [29 referências](../matriz/p0.csv) em 28 posições distintas. 747/01E2 pertence a P02 e H02. Os offsets IL são hexadecimais. Os deslocamentos de dados estão em decimal. As contagens medem locais de código, sem estimar frequência ou dano em partida.

## 1. A05 · Isolar a clonagem

1085/00F7 atribui o campo 743. Os campos 739 e 740 continuam ligados à origem na rota de 1085/0304. Em 749/00BC e 00CF os dois operandos apontam ao método virtual 357. O tipo concreto distingue empréstimo (364, seis escritas) e contrato (357, doze). O limite de 18 por destino depende da presença dos vínculos. Reenviar pode restaurar um valor antigo mesmo que a tela não tenha editado o contrato.

**Proposta** — usar na clonagem uma cópia temporária do modelo com as duas referências ausentes, somente após comprovar que isso não altera outras dependências. Descartá-la a cada destino, inclusive em falha. Não limpar o modelo compartilhado nem substituir as duas chamadas globalmente. Há seis chamadores de 749. O piloto deve verificar se existe espaço para uma intervenção local. Se exigir reescrever o fluxo de clonagem, manter em laboratório.

**Aceitação** — testar os estados de vínculo válidos, dois destinos consecutivos e interrupção entre eles. Atualizar um valor da origem depois da carga para detectar reenvio. Exigir zero chamadas contratuais da clonagem, endereços e valores intactos nos três objetos, transferência de um campo permitido e edição contratual normal fora da clonagem. Controlar A03, A04 e os 15 grupos A06. Os [87 ciclos privados](https://github.com/marcosvilhena87/FMRTE2008.patches.00/blob/8cf28712587faefb8d95b1582f22c2a01eb284d8/docs/fase04-49-1.md) não comprovam esses requisitos no jogo.

## 2. P02 · Manter as quatro edições de identidade

Na 52395, PERSON começa em O+236 no jogador comum e O+292 no híbrido. O ramo híbrido já recebe P = PERSON. O inicializador 754 prepara os campos 748, 749, 750 e 753 para a base do jogador comum. Os RIDs 1170 a 1173 definem os deslocamentos relativos a PERSON.

| Referência | Leitura em 747 | Escrita em 749 | Esperado sobre P | Atual sobre P |
|---|---|---|---:|---:|
| Nome | 01D0 | 00E6 | 44 | 280 |
| Sobrenome | 01E2 | 00FE | 48 | 284 |
| Nome comum | 01F4 | 0116 | 52 | 288 |
| País | 0206 | 012E | 80 | 316 |

**Proposta** — selecionar a base de identidade localmente conforme o tipo confirmado. Conservar os quatro destinos originais no comum e usar os campos 1274, 1275, 1276 e 1273 sobre P no híbrido. Recusar tipo desconhecido antes de iniciar o salvamento. Uma troca global deslocaria os destinos do jogador comum. A receita v2 suprime os envios híbridos e serve apenas de controle.

**Aceitação** — editar cada referência isoladamente e repetir sem edição nos dois perfis. Comparar os quatro campos, as regiões +236 indevidas, contrato, clínica e o caminho 1233/004B. Exigir persistência após reabertura. Separar o ano de nascimento da identidade nos testes M05.

## 3. H01 e H02 · Validar a raiz antes das coleções

**H02** — 747/000E e 749/000C usam o campo 865 igual a 48. No híbrido, 747/01E2 usa P+48 para o sobrenome. O acesso clínico precede a escolha do ramo de identidade. Exigir prova da base PLAYER e do tipo da raiz antes da primeira leitura clínica. Se faltar prova, bloquear a operação clínica antes de acessar a referência. Não inferir outra base por subtração fixa. A colisão está confirmada. Uma escrita indevida continua hipotética.

**H01** — o inicializador 754 contém 0x015E9894 para suspensão e 0x015E9858 para lesão. Na imagem nativa, as tabelas em B+24 e B+12 são 0x015E9884 e 0x015E9848. A diferença de 16 bytes nas duas guardas pode impedir o reconhecimento. Substituir os literais isoladamente poderia habilitar os envios de 749/0034 e 005C a B+32 e B+20. Não liberar essa troca. Alterar só a contagem não mantém necessariamente o vetor coerente.

**Aceitação conjunta** — primeiro H02 em réplica com raiz ausente, sobrenome válido, objeto estranho e raiz comprovada. Depois H01 com lesão, suspensão, ambas e nenhuma nos dois perfis. Exigir preservação de ponteiros, vetores, elementos e contagens em gravação alheia e clonagem. Testar edição clínica legítima separadamente. A supressão dos dois perfis na v3 impede sua adoção.

## 4. Serviços e salvamento

| ID | Evidência no original | Menor intervenção proposta | Condição de aceitação |
|---|---|---|---|
| M01 | 1409/0014 chama a abertura e 0019 guarda o resultado. Há 21 chamadas a 1409 e 21 a 1410. | Validar o retorno nulo antes de disponibilizar a sessão. Invalidar a tentativa anterior e garantir fechamento dos recursos adquiridos. | Abertura negada seguida de nova tentativa válida. Nenhuma operação na sessão inválida. Contagens estáticas iguais não provam fechamento. |
| M02 | 1411/001B descarta o sucesso. 599/0026 obtém o vetor e o converte sem exigir quatro bytes recebidos. Há 22 chamadas diretas a 1411. | Exigir sucesso e tamanho integral antes de converter. Propagar falha distinta de zero e impedir salvamento de carga parcial. | Simular erro, zero bytes, leitura curta e zero válido. Incluir strings, larguras numéricas e sessão interrompida. |
| M03 | 1412/0014 e 1413/0012 descartam sucesso. Os auxiliares 602, 603, 604 e 605 têm respectivamente 3, 33, 51 e 175 chamadas seguidas de pop. | Conferir sucesso e contagem contra o tamanho solicitado. Em 1412 considerar a redução de um byte. Interromper o lote, identificar escritas já feitas e impedir falso sucesso M06. | Injetar retorno falso inclusive com contagem plena, parcial e integral. Exigir falha visível e nenhuma escrita posterior. Não substituir 262 pops isoladamente. |
| M05 | 749 encadeia 673, 716, 845, 959, contratos e identidade. 1233/0034 também chama 357. | Pilotar um único campo em Detalhes. Comparar valor carregado, edição e releitura imediatamente antes da escrita. Abortar em conflito. Verificar depois e invalidar a tela em falha parcial. | Alteração concorrente no próprio campo e em vizinho, repetição sem edição, falha intermediária e recarga. Preservar outras telas, os dois perfis e PT-P07. |

M01 precede M02 e M03. Os serviços precisam de propagação até a interface. Lançar exceções sem consumidores preparados pode deixar recursos abertos. M05 depende ainda de sessão válida e seleção consistente. Uma releitura não elimina a janela entre comparação e escrita. Não prometer transação global nem restaurar cegamente dados concorrentes.

## 5. Reprodução do acervo e reversão

Reexecutadas as [sete receitas da revisão 8cf2871](https://github.com/marcosvilhena87/FMRTE2008.patches.00/tree/8cf28712587faefb8d95b1582f22c2a01eb284d8/patches) em cópias temporárias. Todos os hashes finais corresponderam aos manifestos e as sete reversões recuperaram os bytes originais.

| Receita | Bytes diferentes do original | Decisão |
|---|---:|---|
| PT-P02 | 64 | Controle de supressão |
| PT-H01-H02 | 160 | Isolamento clínico |
| PT-H01-H02-P02 | 224 | Combina as duas limitações |
| M05-411 controle | 1.982 | Restringe 749 a 716 e 845 e suprime outros caminhos |
| M05-411 corrigido | 1.984 | Acrescenta a troca P07 ao isolamento |
| M05-411 restaurado | 1.982 | Mesmo hash do controle, ainda modificado |
| PT-P07 | 2 | Manter separado |

Os testes test_pt_p02, test_clinica e test_m05_lab do acervo passaram (3 + 10 + 11). Não houve execução do editor ou do jogo nesta fase. Para repetir a parte local após definir FMRTE_EXE conforme o [README](../README.md), executar:

```powershell
py -3 -m tools.auditar_p0 $env:FMRTE_EXE
py -3 -m unittest discover -s tests -v
```

Cada futuro piloto deve partir do original, ter manifesto e teste próprios, declarar os intervalos autorizados e rejeitar qualquer diferença externa. Comparar original, candidato e restaurado antes de combinar correções. Reverter o arquivo não recupera a memória nem a partida. Conservar cópias independentes e descartar o ensaio se houver alteração imprevista.
