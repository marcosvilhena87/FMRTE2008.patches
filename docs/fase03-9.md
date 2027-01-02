# Fase 03.9 — Auditoria independente da v21

**Parecer de 02/01/2027. Manter em laboratório.** A v21 não está aprovada para uso numa partida. A auditoria preservou as receitas v14–v21 e não publicou um novo binário. Os testes de caracterização passam quando reproduzem os defeitos conhecidos. O sucesso da execução não autoriza a instalação.

## Base e método

| Imagem | Bytes | SHA-256 |
|---|---:|---|
| Original | 649.728 | e7ba25394eb1f69fc73814a4cbe198a45a5681670f7472a07d9ba9f2a0b3fb07 |
| PT-P02-lab v21 | 656.384 | f100f6ea03498d85bf4a975fa4fe0716d1d541d89ba0f2bf603f50dfa3fbda2c |

O [leitor independente](../tools/audit039.py) usa o layout dessas duas imagens autenticadas, sem importar geradores. Percorre as 1.421 linhas MethodDef, traduz os endereços pelas seções PE e contabiliza cabeçalho, IL, alinhamento e cláusulas de exceção. Compara os metadados após neutralizar somente os RVAs dos corpos alterados. Os recursos originais e os bytes de relocação coincidem. A [matriz dos 30 RIDs](../matriz/audit039.csv) contém os hashes do corpo completo, tamanhos de IL e quantidades de cláusulas. Permanecem iguais 1.391 definições.

O [ensaio independente no CLR](../tools/audit039_x86.cs) comparou assinaturas, nomes de tipos, IL, pilha declarada, assinatura local e cláusulas, preparando por JIT os 30 métodos nas duas imagens. A enumeração coincidiu com o leitor estático. O [executor](../tools/audit039_x86.ps1) reaplica também casos anteriores diretamente à v21 e identifica as réplicas de teste. Não houve acesso a uma partida.

## Dois defeitos que impedem o avanço

### 1. Corpos com quatro bytes compartilhados

| Fim da tabela de exceção | Início do novo cabeçalho | Intervalo físico inclusivo |
|---|---|---|
| 1348, varredura de 64 bits | 1394, temporizador | 0x3EE9C–0x3EE9F |
| 1374, varredura de 64 bits | 602, gravador | 0x3F448–0x3F44B |

O original, a v14 e a v15 são disjuntos. A v16 instalou os novos cabeçalhos sobre os quatro bytes finais das últimas cláusulas finally. As duas sobreposições persistem até a v21. A reserva do M03 verificava se os bytes eram zero. Esses zeros pertenciam a campos finais das cláusulas de exceção. Na v21 ambas as regiões começam com 1B 30 04 00. O CLR testado aceitou as imagens. Não se observou falha de execução causada por esses bytes, mas dois métodos passam a depender da mesma área física.

**Correção proposta.** Reservar intervalos completos até o fim das seções de exceção. Reposicionar os gravadores em nova receita, verificar colisões antes e depois da montagem e exigir zero interseções. Manter a caracterização das versões históricas separada do teste de aceitação da sucessora.

### 2. Alteração concorrente perdida no P02

O teste preparou uma edição da primeira referência, trocou externamente o valor do slot após a carga e chamou 749 na ficha separada. Tanto no jogador comum como no híbrido, a v21 sobrescreveu a alteração externa. O hospedeiro anterior compara o valor esperado antes da chamada. O método recebe o novo valor, mas não recebe a referência original da carga. Ele reconfere o valor encontrado no início da operação, já alterado. Essa falha foi reproduzida sem a verificação externa do hospedeiro. Não demonstra uma ação disponível na interface original.

**Correção proposta.** Capturar a versão carregada junto de sessão, tipo, índice, ID, O, P e campo selecionado. Comparar novamente no limite da escrita. Sem versão confiável, recusar. A alteração externa deve sobreviver a uma tentativa obsoleta. Uma releitura isolada não garante atomicidade.

## Revisão funcional dos oito P0

A [matriz de decisões](../matriz/fase03-p0.csv) mantém o histórico e recebe uma coluna da auditoria. A [matriz de bloqueios](../matriz/audit039-bloqueios.csv) define o critério de avanço de cada achado.

| P0 | RIDs alterados | Evidência e restrição |
|---|---|---|
| M01 | 1409, 1410 | Abertura recusada nos 21 consumidores. Os 21 contêm finally de fechamento. O fechamento é uma tentativa e sua exceção pode ocultar a causa inicial. |
| M02 | 594–601, 1344–1348, 1372–1374, 1411 | 22 pontos protegidos. Falha de leitura deixa de virar zero. Reavaliar varreduras interrompidas, mutex e apresentação de falhas na interface. |
| M03 | 602–605, 1394, 1412, 1413 | Contagem e retorno verificados. O lote interrompido pode conservar envios anteriores. Repetição cega não é recuperação. |
| A05 | 1085 | O clique em réplica recusou o segundo destino inválido e repetiu duas clonagens. A cópia de trabalho exclui FULL e LOAN. Ainda há gravações não contratuais amplas. |
| H02 | 747, 749 | PLAYER e PERSON separados. O sobrenome é omitido no salvamento comum. A ficha híbrida completa permanece bloqueada. |
| H01 | 747, 749 | Oito releituras clínicas recuperaram as contagens. Os setters 718 e 720 zeram a cópia local. Os comandos coletivos 1144 e 1145 ainda chamam 749, cuja rota geral não transmite essas contagens. A interface coletiva não foi executada. |
| M05 | 423 | Ano comum isolado, dois bytes, com confirmação. País, valor e preço são ignorados nesse método. Mudanças de dia e mudanças de ano incompatíveis com o ordinal são recusadas. O fluxo geral anterior continua em outros chamadores. |
| P02 | 749 | Oito edições isoladas e releituras em ficha nova. A seleção explícita depende do hospedeiro. A ficha sem Information e os marcadores −1 não são um fluxo normal da tela. |

747 e 749 aparecem em mais de uma linha. O total de 30 conta cada método uma vez. As observações sobre funções suprimidas são relativas ao original. Os defeitos de versões intermediárias não são necessariamente novos na v21.

Na [réplica de clonagem](../tools/audit039_lab.py), construtores sintéticos substituem entidades aninhadas, quatro chamadas de gravação são neutralizadas e o teste dispensa mensagens modais. No ensaio de salvamento comum, a tentativa de mudar o sobrenome e zerar contagens não alterou esses dados. Três outras referências foram escritas. O teste mede o trecho residual de 749 e não o efeito total de uma edição em jogo.

## Reversibilidade

Os [testes históricos](../tests/test_audit039.py) aplicam cada versão v14–v21 ao mesmo original em diretório próprio, restauram e comparam todos os bytes. Também exigem recusa de backup truncado sem publicar a saída. Recuperar o editor exige o backup correto e não restaura dados já enviados ao FM.

## Plano de homologação controlada na build 52395

| Ordem | Ambiente e execução | Evidência para avançar |
|---|---|---|
| 1 | Nova receita offline. Separar intervalos de EH, corrigir a versão carregada no P02 e impedir sucesso silencioso em ações indisponíveis. | Zero sobreposições, conflito sem envio nos dois perfis, regressão CLR e restauração integral. |
| 2 | Windows, sem partida. Exercitar os controles reais de Detalhes, ficha híbrida, Clone Center e comandos coletivos. | Ações válidas preservadas, indisponíveis identificadas antes de alterar a ficha e erros sem falso sucesso. |
| 3 | Somente leitura. Conferir hash do FM, sessão, cópia descartável pausada e salvamento automático desativado. Capturar duas amostras independentes dos jogadores 8825510 e 2882. | Tipo, ID, O, P, referências, 100 campos, peso, data, FULL, LOAN e coleções clínicas estáveis. Parar diante de divergência. |
| 4 | Uma operação por sessão de teste. Começar com salvamento sem edição, depois ano comum e quatro referências por perfil separadamente. Provocar conflito antes de confirmar. | Zero envios sem mudança ou em conflito. Apenas dois bytes elegíveis no ano ou quatro na referência. Preservar vizinhos, inclusive os deslocados em 236 bytes. |
| 5 | Testar edição contratual direta em separado, dois destinos de clonagem, exclusões, repetição e falha intermediária. Ensaiar estados clínicos sem modificar contagens isoladas. | Zero envios contratuais na clonagem. Lista dos demais envios revisada. Preservação de origem, vetores, elementos e todos os campos não selecionados. |
| 6 | Salvar como em cópia nova, encerrar e reabrir. Resolver os objetos por ID novamente, desfazer a edição e repetir o ciclo. | Comparar nomes, país, datas e vínculos por significado, sem exigir os mesmos endereços entre sessões. Registrar resultados antes, depois, reabertura e retorno. |

O SHA-256 esperado de fm.exe é `157f484be2ead4ab27006d1002c2c666a7228197b88b14c8d026e76f31b1d62d`. Em erro parcial, interromper, registrar a releitura e descartar a sessão sem salvar. Não compensar com ponteiros antigos. Os passos em partida estão pendentes e não são instruções de uso da v21.

## Reprodução offline

No Windows PowerShell de 64 bits, com Python no PATH e FMRTE_EXE apontando para o editor original, executar na raiz

```powershell
python -m unittest discover -s tests -p test_audit039.py -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File .\tools\audit039_x86.ps1 -Original $env:FMRTE_EXE
```

A [execução Windows do commit 1482555](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53339083950) concluiu os 163 testes, incluindo as oito reversões e as contraprovas no CLR 4 x86. Localmente foram 161 aprovados e dois ignorados. O registro AUD039_STALE confirma a perda da atualização externa nos dois perfis.
