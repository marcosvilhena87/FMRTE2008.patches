# FMRTE2008.patches

Correções pontuais e reversíveis do editor original FMRTE 2008. Cada correção deve identificar o defeito, limitar a alteração às instruções necessárias e demonstrar a restauração byte a byte. O editor e as partidas ficam fora do repositório.

## Fase 03 · Prioridades do editor original

A [revisão dos oito P0](docs/fase03.md) define M01 como primeiro ensaio em réplica. A [matriz de decisões](matriz/fase03-p0.csv) cruza cada achado com o original e os controles da Fase 02. Consulte também as [339 chamadas auditadas](matriz/fase03-chamadas.csv). Nenhuma receita P0 foi liberada.

## Fase 02 · Encerramento experimental

A [auditoria final](docs/fase02-15.md) confirmou a reversão das nove receitas de laboratório e a persistência do peso de Dorinel na 52395 pelo script externo. **Nenhuma receita de clonagem foi liberada para uso em partida.** O cenário A05 com origem contratada e dois destinos continua aberto. Consulte a [matriz de decisões](matriz/fase02-fechamento.csv) antes de executar os ensaios históricos.

## PT-P07 · Gravação de MAC e MAD

O editor original troca os valores de meia-atacante central e direito ao gravar posições, inclusive sem edição. O [manifesto](patches/PT-P07.json) troca duas referências no método RID 845 (IL 486 e 510). Apenas dois bytes mudam. Veja o [mapa](matriz/PT-P07.csv) e os [perfis](matriz/PT-P07-builds.csv).

Na [Campanha 02](https://github.com/marcosvilhena87/FMRTE2008.patches.00/blob/8cf28712587faefb8d95b1582f22c2a01eb284d8/docs/campanha02.md), a build 52395 teve oito primeiras gravações corretas em oito ensaios com a cópia corrigida. Original e restaurado reproduziram a inversão. Os quatro cenários foram gravar sem editar e editar MAE, MAC ou MAD isoladamente. A [grade histórica](matriz/PT-P07-homologacao.csv) também inclui outros casos. As builds 44497, 48774 e 52512 seguem sem homologação dinâmica aqui.

## Uso no PowerShell

Com Python 3, na raiz do projeto, ajuste o caminho do editor. Use destinos novos e mantenha a cópia corrigida junto do arquivo de backup. Para validar no jogo, use uma cópia da partida.

```powershell
$env:FMRTE_EXE = 'C:\FMRTE2008\FMRTE.exe'
$plano = 'patches/PT-P07.json'
py -3 -m tools.verificar $env:FMRTE_EXE
py -3 -m unittest discover -s tests -v
py -3 -m tools.patches simular $env:FMRTE_EXE $plano
py -3 -m tools.patches aplicar $env:FMRTE_EXE $plano corrigido.exe
py -3 -m tools.patches reverter corrigido.exe $plano restaurado.exe
(Get-FileHash $env:FMRTE_EXE).Hash -eq (Get-FileHash .\restaurado.exe).Hash
```

A comparação deve retornar True. A aplicação preserva a entrada e cria corrigido.exe.original.bak. A reversão valida a cópia e o backup antes de gerar restaurado.exe. Ela não desfaz edições já gravadas na partida. Sem FMRTE_EXE, a suíte pula os testes de integração.

## Origem

O aplicador, o verificador, o manifesto, os testes e os dados de referência vieram da [revisão 8cf2871](https://github.com/marcosvilhena87/FMRTE2008.patches.00/tree/8cf28712587faefb8d95b1582f22c2a01eb284d8). Os experimentos de clonagem deste repositório estão separados das correções liberadas.

## Planejamento

O [plano de correções](docs/plano.md) define a ordem dos ensaios e os critérios de reversão. A [matriz dos 82 achados](matriz/plano.csv) registra uma decisão e um teste por item. Somente PT-P07 integra esta versão.

### Fase 01 · Oito achados P0

A [análise do original e das sete receitas](docs/fase01.md) detalha os limites das correções propostas. A [matriz CIL](matriz/p0.csv) permite repetir a conferência local com `py -3 -m tools.auditar_p0 $env:FMRTE_EXE`. Nenhum P0 foi liberado para uso em partida.

### Fase 02 · PT-A05 experimental

[Ensaio de isolamento contratual](docs/fase02.md) em cópia descartável. A receita v5 é exclusiva de laboratório offline. Não carregar no jogo. PT-P07 continua sendo a única correção destinada a uso no escopo homologado.

### Fase 02.1 · Auditoria do piloto

[Resultados, limites e reprodução no CLR x86](docs/fase02-1.md). O ensaio de releitura mostra que dois destinos podem receber valores diferentes. A seleção da própria origem continua possível no trecho testado. Não usar em partida.

### Fase 02.2 · PT-A05.2 e A03

[Resultado, limites e reprodução no Windows](docs/fase02-2.md). A receita v6 acrescenta vetos de autoclonagem. O controle de lote é externo ao editor. A validação CLR x86 permanece pendente. Não usar o piloto em partida.

### Fase 02.3 · Homologação isolada no CLR x86

[Relatório e limites](docs/fase02-3.md) · [Execução nº 6](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53228499655/job/164835722734). A pendência de execução das réplicas foi resolvida com 22 casos aprovados por versão. A v7 restaura Relations. A aprovação continua restrita ao laboratório.

### Fase 02.4 · Preservação contratual no CLR x86

[Resultados e controles positivos](docs/fase02-4.md). O ensaio conserva o despacho contratual e substitui as escritas externas por contadores privados. O piloto PT-A05.3 não foi alterado. O uso em partidas continua pendente.

### Fase 02.5 · Auditoria de gravação e preparação da 52395

[Relatório](docs/fase02-5.md) · [Matriz de controle](matriz/controle52395.csv). A réplica com savePlayer integral demonstrou reenvio mesmo com as 15 exclusões. A verificação dos arquivos passou. A gravação em partida permanece bloqueada.

### Fase 02.6 · Validação prévia e origem fixa por clique

O [PT-A05.4 experimental](docs/fase02-6.md) valida o lote antes da primeira chamada a 749. A v8 pode ser conferida com `py -3 -m tools.preparar_52395 $env:FMRTE_EXE $env:FM_52395_EXE --versao 8`. A v7 permanece como opção padrão do verificador. Nenhuma dessas receitas está liberada para partidas.

### Fase 02.7 · Auditoria dos 912 bytes

A [revisão do PT-A05.4](docs/fase02-7.md) reduziu a diferença para 510 bytes no PT-A05.5 e recuperou a mensagem detalhada. Use `--versao 9` no verificador de arquivos. As 15 exclusões preservam valores selecionados, mas ainda há reenvio de dados. Uso restrito ao laboratório.

### Fase 02.8 · Escrita seletiva em réplica

O [ensaio PT-A06-peso-lab](docs/fase02-8.md) restringe 749 ao peso em um banco sintético. Valida exclusão, conflito e retorno de escrita. A v10 é exclusiva do laboratório e não substitui a v9.

### Fase 02.9 · Auditoria dos seis chamadores

A [v11 de laboratório](docs/fase02-9.md) mantém o RID 749 original e separa a seleção da clonagem. O hospedeiro testa dois perfis injetados, as 15 exclusões e falhas de leitura. A build 52395 permanece bloqueada para gravação.

### Fase 02.10 · Perfil automático na réplica 52395

A [v12](docs/fase02-10.md) classifica jogador e jogador-técnico por dois marcadores e confere ID e peso em releitura. O leitor offline aceita duas capturas binárias da mesma raiz. A classificação na interface e a gravação em partida permanecem pendentes.

### Fase 02.11 · Clique integrado em laboratório

O [PT-A06-click-lab](docs/fase02-11.md) combina a identificação automática e as 15 opções no mesmo clique WinForms. O adaptador x86 é obrigatório. Os ensaios usam banco sintético e não autorizam gravação em partida.

### Fase 02.12 · Auditoria do painel original

A [auditoria](docs/fase02-12.md) exercitou o controle original em português e inglês, conferiu os [100 campos](matriz/clone-100.csv) nos dois perfis e reproduziu A01 nos três comandos coletivos. O hospedeiro continua necessário. A gravação em partida permanece bloqueada.

### Fase 02.13 · Leitura da build 52395

A [coleta de Igor e Dorinel](docs/fase02-13.md) registrou duas leituras concordantes dos 100 campos por perfil. A prévia do peso teve zero envios. A coleta inicial deixou o empréstimo do híbrido em aberto.

### Fase 02.13.1 · Vínculos do jogador-técnico

A [investigação nativa](docs/fase02-13-1.md) identificou a contagem de contratos dos dois perfis. O [novo coletor](tools/a05131.ps1) salva em json e mantém a gravação bloqueada. Na partida observada, Dorinel apresentou um único FULL e nenhum LOAN. Os 100 campos de cada perfil coincidiram com a coleta anterior.

### Fase 02.13.2 · Peso e preservação

O [ensaio do Clone Center](docs/fase02-13-2.md) isolou o peso em O+28 nos dois perfis. A reversão foi conferida em banco privado. P02 e P07 permanecem abertos nos caminhos originais e a escrita na partida continua bloqueada.

### Fase 02.13.3 · Revalidação e recuperação

A [auditoria do peso](docs/fase02-13-3.md) cobre alterações na origem e no destino, cópias incompletas e recuperação condicionada ao estado observado. A compensação funciona em réplicas privadas. Conflitos encerram a sessão e podem deixar o peso alterado. A partida permanece protegida contra escrita pelo coletor.

### Fase 02.13.4 · Compensação pelos RIDs originais

O [ensaio de recuperação](docs/fase02-13-4.md) usa 604 e 598 intactos em um vetor privado no CLR x86. O [pré-ensaio na 52395](tools/a05134.ps1) lê a partida e testa os efeitos em cópias Python. A gravação no jogo continua bloqueada.

A coleta 02.13.4 confirmou concordância dos 200 campos com a 02.13.1 e registrou uma alteração e duas restaurações em cópias. Não houve envio ao FM.

### Fase 02.13.5 · Retornos nativos e cópia descartável

A [auditoria](docs/fase02-13-5.md) confronta os retornos de 1417 e 1418 com os métodos 1411 e 1413 no CLR x86. Com o FM fechado, o [preparador](tools/a05135.ps1) cria uma cópia verificada e aguarda a confirmação do operador para fazer a coleta somente em leitura.

O pré-ensaio da 02.13.5 registrou arquivos iguais e zero envios ao jogo. Os 200 campos coincidiram com a referência. Os resumos das coleções diferiram entre sessões, com contagens estáveis. A escrita continua bloqueada.

### Fase 02.13.6 · Escrita experimental em cópia descartável

O [procedimento](docs/fase02-13-6.md) altera o peso em memória e tenta restaurá-lo imediatamente. Use **somente a nova cópia descartável**, nunca salve e encerre a partida ao final. O relatório do operador confirmou o ciclo 72 → 85 → 72 kg na build 52395 e a restauração dos 27.637 bytes monitorados. Persistência após reabertura ainda não testada.

### Fase 02.14 · Persistência em três sessões

O [roteiro](docs/fase02-14.md) exige duas operações de Salvar como na interface do FM e duas reaberturas. O [preparador](tools/a0514.ps1) deve ser iniciado com o FM fechado. Esta fase altera memória em cópias descartáveis. O relatório das três sessões confirmou 85 kg após a primeira reabertura e 72 kg após a segunda, com os campos protegidos preservados.

### Fase 03.1 · PT-M01 experimental

A [auditoria de abertura e fechamento](docs/fase03-1.md) cobre os [21 consumidores](matriz/m01.csv). O piloto afeta apenas os RIDs 1409 e 1410 e permanece restrito ao laboratório. O fechamento em caso de exceção nos consumidores e a integração à interface estão pendentes.

### Fase 03.2 · PT-M02 experimental

O [piloto de leitura](docs/fase03-2.md) incorpora M01, valida o retorno e a quantidade de bytes e protege o fechamento nos [16 leitores](matriz/m02.csv). Os cinco gravadores e a interface continuam pendentes. Uso exclusivo em laboratório.

### Fase 03.3 · PT-M03 experimental

O [piloto integrado](docs/fase03-3.md) incorpora M01 e M02 e verifica a contagem e o retorno nativo nos [cinco gravadores](matriz/m03.csv). O fechamento cobre os 21 consumidores. A reversão restaura o executável. Uma gravação parcial pode ter alterado dados antes da exceção. Uso exclusivo em laboratório.

### Fase 03.4 · Isolamento contratual no Clone Center

O [PT-M03-A05-lab v17](docs/fase03-4.md) acrescenta ao M03 somente o clique do RID 1085. A cópia de trabalho recebe Relations do destino e deixa de encaminhar FULL e LOAN. A edição contratual fora da clonagem conserva seus gravadores. Uso exclusivo em laboratório. H02, P02 e o controle das demais gravações continuam pendentes.

### Fase 03.5 · H02 na build 52395

O [piloto v18](docs/fase03-5.md) distingue PLAYER de PERSON antes do acesso clínico. O salvamento híbrido permanece bloqueado e o jogador comum não envia contagens clínicas nem a referência de sobrenome por 749. Os comparandos de H01 continuam pendentes. Uso exclusivo em laboratório.

### Fase 03.6 · H01 na build 52395

O [piloto v19](docs/fase03-6.md) reconhece as coleções de lesões e suspensões após validar PLAYER e PERSON. Preserva o bloqueio de envios clínicos e do salvamento híbrido. A alteração das caixas na interface não trata a condição. Uso exclusivo em laboratório.

### Fase 03.7 · M05 em Detalhes

O [piloto v20](docs/fase03-7.md) restringe o salvamento de Detalhes ao ano de nascimento do jogador comum na 52395. Os demais controles não são salvos nessa experiência. Exige identidade e data estáveis e confirmação por releitura. Uso exclusivo em laboratório.

### Fase 03.8 · Identidade do jogador-técnico

O [piloto P02 v21](docs/fase03-8.md) testa a edição isolada das quatro referências de PERSON. O ensaio usa uma ficha separada dos controles da tela. O salvamento geral do híbrido permanece bloqueado. Releitura em memória privada não comprova persistência em partida.

### Fase 03.9 · Auditoria independente da v21

**Não liberar a v21 para partida.** A [auditoria e o plano 52395](docs/fase03-9.md) registram duas sobreposições de corpos, perda de uma alteração concorrente nos dois perfis e funções indisponíveis. Ver os [30 métodos](matriz/audit039.csv) e os [oito critérios de avanço](matriz/audit039-bloqueios.csv).
