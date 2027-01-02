# Fase 02 · PT-A05 experimental

**Somente laboratório offline. Não abrir esta cópia com uma partida.** O piloto isola as chamadas contratuais no modelo simulado. A preservação efetiva na memória do FM e após reabertura ainda precisa de homologação. A receita parte exclusivamente do original, sem PT-P07.

## Causa e intervenção

Em 1083/0019 o Clone Center carrega currentP pelo construtor 744. Em 1085 o original constrói duas vezes o destino, descarta a primeira instância e coloca a própria origem em V3. Redireciona ponteiros dos subobjetos, mas deixa Contract e Loan na origem. Em 749/00BC e 00CF, callvirt 357 pode chegar a 364 no empréstimo. Resultam até 12 envios de contrato e seis de empréstimo por destino. A contagem descreve locais possíveis, sem comprovar dano.

A [receita v5](../patches/PT-A05-lab.json) conserva a primeira leitura do destino em V2. No lugar da segunda, cria V3 com o construtor 744 a partir de currentP.Pointer. Redireciona V3.Pointer ao destino e zera as duas referências apenas em V3. Os campos públicos 739 e 740 são verificados no original. O RID 749 já ignora referências nulas. Nenhum contrato é redirecionado ao destino.

| Intervalo IL inclusivo em 1085 | Intervenção |
|---|---|
| 0038–0064 | Criar V3, redirecionar o ponteiro, isolar vínculos e conservar Attributes próprio |
| 007B–008B | Evitar compartilhar Personality com currentP |
| 00A2–00B2 | Evitar compartilhar Information com currentP |
| 00C9–00D9 | Evitar compartilhar Positions com currentP |

Os espaços restantes recebem nop. As entradas e saídas dos quatro intervalos têm pilha vazia. Não há salto para seu interior. O cabeçalho, os 940 bytes de comprimento, os três tratadores e o limite de pilha 4 permanecem. Os redirecionamentos dos quatro subobjetos e a atribuição de Relations em 00F7 continuam originais. O switch das exclusões começa em 0127. Nenhuma das 18 atribuições diretas ou via setters dos 15 casos repõe 739 ou 740.

**Mudança observável** — a origem é relida por destino. Uma atualização entre iterações pode produzir resultados diferentes. O piloto pressupõe origem estável, ponteiros válidos e jogadores distintos. A cópia de trabalho é uma instância gerenciada nova. Ela não duplica a memória nativa. O construtor ainda lê contratos. O isolamento ocorre antes da gravação. A falha de um destino não desfaz os anteriores.

## Resultados

- 85 bytes diferentes dentro de quatro intervalos no único RID 1085. O leitor independente de [FM2008.mapping](https://github.com/marcosvilhena87/FM2008.mapping/tree/30cfda52f251362bbfb769260f285693df70558f) comparou os 1.421 métodos. Somente 1085 apresentou instruções diferentes.
- [Testes](../tests/test_a05.py) interpretam os bytes de 1085/0031–00FB e 749/00AE–00D3 com construtores e acessores simulados. O original envia as referências disponíveis da origem. O piloto produziu zero chamadas contratuais em 128 preparações (64 combinações de quatro estados por objeto e dois destinos sucessivos). Inclui estados sintéticos sem garantia de ocorrência no jogo.
- O controle positivo verifica valores da origem preparados com ponteiros do destino. A segunda iteração descarta alterações da primeira cópia. O ensaio de ausência de origem interrompe o construtor simulado. Não simula leitura nativa curta, execução integral do evento nem alterações reais de memória.
- Aplicação e reversão por backup verificadas com comparação integral. Entrada já modificada, manifesto adulterado e backup inválido foram recusados. O aplicador mantém a versão 1 e substitui referências a módulos ausentes das versões 2 a 4 por rejeição de formato. Os experimentos antigos continuam no acervo.

| Imagem | SHA-256 |
|---|---|
| Original e restaurada | e7ba25394eb1f69fc73814a4cbe198a45a5681670f7472a07d9ba9f2a0b3fb07 |
| PT-A05-lab | 854aba4f34f111a3ab3bc52f7501c7b5f359336ca55eeb33a49b7f3282262d7e |

## Reprodução sem iniciar a imagem

Na raiz, defina FMRTE_EXE conforme o [README](../README.md). Use caminhos de saída inexistentes em diretório descartável.

```powershell
$plano = 'patches/PT-A05-lab.json'
py -3 -m unittest discover -s tests -v
py -3 -m tools.patches simular $env:FMRTE_EXE $plano
py -3 -m tools.patches aplicar $env:FMRTE_EXE $plano A05.lab
py -3 -m tools.patches reverter A05.lab $plano A05.restaurado
(Get-FileHash $env:FMRTE_EXE).Hash -eq (Get-FileHash A05.restaurado).Hash
```

## Antes de qualquer liberação

1. Verificar o método no CLR x86 isolado com acesso ao jogo desativado. Instrumentar o despacho real de 357 e 364, as exclusões, falha no segundo destino e atualização da origem. Rejeitar seleção inválida ou coincidente antes dos ensaios.
2. Avaliar os riscos independentes de A03, A04, A06, P07, clínica e M05. Não presumir segurança das demais gravações. Se a origem variar, interromper e revisar a política de releitura.
3. Só depois, na 52395, comparar cópias descartáveis equivalentes com original, piloto e restaurado. Exigir um campo permitido efetivamente transferido, contratos e empréstimos estáveis nos três jogadores, zero envios contratuais da clonagem, edição contratual normal fora dela e persistência após reabertura. Reverter o editor não restaura a partida.

A [auditoria 02.1](fase02-1.md) amplia a verificação das exclusões, da recuperação e da releitura. O estado do piloto permanece experimental.
