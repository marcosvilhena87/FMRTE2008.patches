# Fase 03.1 · M01 e a abertura do processo

**Decisão.** Manter [PT-M01-lab](../patches/PT-M01-lab.json) como piloto reversível, sem distribuição para partidas. O ensaio muda a abertura e o fechamento da classe compartilhada. As exceções novas podem sair dos consumidores originais. A recuperação na interface e a limpeza garantida após uma operação interrompida continuam abertas.

## Auditoria do original

| RID | Constatação | Consequência |
|---|---|---|
| 1405 | Inicializa o campo 1495 com IntPtr.Zero | Um leitor novo começa sem recurso |
| 1409 | Passa máscara 1080 (0x438), herança habilitada e ID do processo a 1415 em IL_0014. Armazena o resultado em IL_0019 e retorna | Publica zero na falha e pode substituir uma abertura ainda ativa |
| 1415 | Importação nativa OpenProcess sem corpo CIL | O contrato é verificado no chamador. A importação foi preservada |
| 1410 | Em IL_0006 chama 1416. Tenta exibir CloseHandle failed por MessageBox no tratamento local | Após sucesso mantém no campo o número do identificador já fechado. Uma repetição pode atingir um número reutilizado |

A [matriz dos 21 métodos](../matriz/m01.csv) registra os offsets IL em hexadecimal. Os 12 métodos 594–605 criam instâncias locais. Os oito leitores 594–601 e os quatro gravadores 602–605 chamam 1409 antes da operação. Os nove demais usam campos de instância. Os RIDs 1344–1348 usam o campo 1460, 1372–1374 usam 1470 e 1394 usa 1477. O último efetua três chamadas diretas a 1413, sem passar por 602–605.

Há 21 locais de abertura e 21 de fechamento. Nenhum dos 21 fecha em finally. Os quatro finally de 1345–1348 chamam Dispose e terminam antes de 1410. Esses quatro métodos também leem diretamente 1495 para chamar 1408. A guarda apenas em 1411 seria tardia. A via de escrita de 1394 tampouco seria coberta.

## Intervenção medida

O [gerador](../tools/m01.py) exige a imagem original de 649.728 bytes. O piloto preserva a assinatura, o nível de acesso, a herança e as importações. A questão de herança e a redução de permissões ficam separadas para evitar mudar o comportamento de todos os consumidores sem ensaio próprio.

* **1409** recusa um campo já ocupado sem substituir o recurso anterior. Após 1415, só publica resultado diferente de zero. Na negativa lança InvalidOperationException antes do retorno ao consumidor. A classe não fornece diagnóstico nativo detalhado. A sentinela −1 foi ensaiada como conteúdo inválido do campo, não como retorno normal de OpenProcess.
* **1410** retorna imediatamente se o campo está zerado, recusa −1, confere o retorno de 1416 e zera o campo após sucesso. Em falha preserva o campo e propaga a exceção com a mensagem anterior. Isso substitui o tratamento gráfico local. Um campo positivo obsoleto não tem prova de titularidade. Não se deve repetir o fechamento de um identificador incerto.
* **Perímetro**. A janela original de 124 bytes em 0x3F914–0x3F98F acomoda os corpos de 49 e 52 bytes com cabeçalhos tiny. O RVA de 1410 passa de 0x41740 para 0x41748. Há 105 posições diferentes na janela e uma no registro MethodDef em 0x7AE70. Não há nova seção. A comparação independente por CILReader das 1.421 definições encontrou diferenças apenas em 1409 e 1410. A redução é de escopo. Não foi provado um mínimo absoluto de bytes.
* **Reversão**. O aplicador compara o manifesto e o hash, exige backup idêntico e recusa saídas já existentes. A restauração recuperou os 649.728 bytes. SHA-256 do original e do restaurado `e7ba25394eb1f69fc73814a4cbe198a45a5681670f7472a07d9ba9f2a0b3fb07`. Piloto `bbe66ae407d713b1a6d73378dda42132a36d45852098ebfba722093b8da96586`.

## Ensaio no CLR 4 x86

O [hospedeiro](../tools/m01_x86.cs) usa o PID 0 como falha real de abertura, sem requerer alterações de permissões. Esse caso não demonstra especificamente uma recusa por ACL. O controle positivo usa o processo de teste e um buffer próprio com o valor 72. No original a abertura inválida retorna normalmente com zero. No piloto a operação é interrompida. O ensaio compara os handles com GetHandleInformation, verifica reabertura com recurso ativo, fechamento repetido, recuperação após negativa e leitura 598. São 32 ciclos por imagem.

A interrupção simulada após a abertura é protegida pelo finally do **hospedeiro**. O editor continua sujeito a vazamento se um consumidor lançar antes de 1410. Também faltam testes da janela real, concorrência, saída do processo durante a operação e falha nativa de fechamento de um recurso válido. M04, M02, M03 e S06 permanecem independentes. Não iniciar o editor com esta réplica.

Na raiz do projeto com FMRTE_EXE apontando ao original, executar em Windows

```powershell
py -3 -m tools.m01 $env:FMRTE_EXE
py -3 -m unittest discover -s tests -p test_m01.py -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File .\tools\m01_x86.ps1 -Original $env:FMRTE_EXE
```

O último comando requer Python 3 disponível como python. As imagens temporárias são removidas ao término. Não é preciso abrir o FM.

## Resultado e continuidade

A [execução Windows CLR x86](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53321466272/job/165130975855) aprovou 138 testes Python. O controle original e a cópia completaram 32 ciclos cada. No piloto, os 21 consumidores foram invocados por reflexão com abertura negada e interrompidos em OpenProcess antes da operação. Os consumidores com estado persistente receberam o leitor de teste em instâncias isoladas. Os fluxos bem-sucedidos dos 21 consumidores não foram homologados. A suíte local aprovou 136 testes com duas omissões específicas de Windows.

Antes de promover o piloto, testar a propagação de falhas no caminho de leitura 598, incluindo descarte garantido no consumidor e bloqueio da carga parcial. Essa verificação pode acompanhar M02 na 03.2. A validação dos demais consumidores deve ocorrer antes de substituir o serviço compartilhado em produção.
