# Fase 03.8 — P02 na build 52395

**Decisão de laboratório.** O [piloto v21](../patches/PT-P02-lab.json) permite testar uma referência de identidade por operação nos dois perfis. O hospedeiro prepara a edição em uma ficha separada. O salvamento geral do jogador-técnico continua bloqueado. A interface de Detalhes permanece com o escopo da [v20](fase03-7.md). Não instalar em partida.

## Auditoria de bases

O é o início de PLAYER e P é PERSON. No comum, 744 fornece O e P fica em O+236. Na rota híbrida, 422 chama 1183 e fornece P a 746 com tipo 1. O campo 729 guarda P. O candidato a PLAYER fica em P−292. A conferência do fm.exe 52395 reproduziu as 62 tabelas e 175 entradas da [análise de RTTI](https://github.com/marcosvilhena87/FMRTE2008.patches.00/blob/main/docs/fase04-8-1.md). O piloto pressupõe a build indicada. Não autentica dinamicamente o processo.

| Campo | PERSON | Jogador comum | Híbrido correto | Híbrido no 749 original |
|---|---|---|---|---|
| Primeiro nome | P+44 | O+280 | O+336 | O+572 |
| Sobrenome | P+48 | O+284 | O+340 | O+576 |
| Nome comum | P+52 | O+288 | O+344 | O+580 |
| País | P+80 | O+316 | O+372 | O+608 |

Cada posição contém uma referência de quatro bytes. O erro é de 236 bytes em todos os casos. A [matriz de rastreabilidade](../matriz/p02.csv) registra as instruções originais em hexadecimal e os deslocamentos em decimal.

- **747** carrega as referências híbridas em 01D0, 01E2, 01F4 e 0206 a partir de P. A leitura inicial de ID ainda passa pelo deslocamento comum antes de o ramo híbrido usar P+20. A origem clínica continua sendo O+48.
- **754 e 1171** inicializam, respectivamente, os deslocamentos comuns e os de PERSON. Alterar globalmente essas constantes deslocaria acessos corretos.
- **749 original** usa os deslocamentos de 754 mesmo quando o campo 729 já contém P. O controle sintético reproduziu as quatro escritas deslocadas. Não se conhece a função dos quatro locais atingidos em uma partida.
- **1233** recebe a base de treinador e usa os quatro deslocamentos de 1171. É o controle positivo para PERSON. A rotina também possui outros envios fora do recorte de identidade.

## Integração e limites

O [gerador](../tools/p02.py) autentica o original e reconstrói a v20. A comparação independente de 1.421 definições encontrou somente o RID 749 diferente da v20 e 30 métodos diferentes do original. O corpo de 2.164 bytes ocupa a janela já disponível. O arquivo mantém 656.384 bytes. Não há alterações de metadados de campos, de constantes globais ou dos métodos 747, 754, 1171 e 1233.

O RID 749 calcula O e P em variáveis locais. Verifica os dois tipos, a raiz e as coleções clínicas de H02/H01 e reconfere as assinaturas. A nova rota exige uma ficha sem Information, com um único campo solicitado entre 725 e 728. O valor −1 nos outros três campos é uma convenção exclusiva do hospedeiro. O caminho regular com Information preserva os despachos comuns da v20, inclusive A05, e veta o híbrido antes dos envios gerais. Os testes anteriores do Clone Center continuam em réplicas próprias.

No caminho isolado, o hospedeiro compara o valor esperado antes de entregar a ficha. O método confere o ID em P+20 e restringe o envio a uma posição. Referências não nulas alteradas devem ser alinhadas, externas ao bloco clínico e compatíveis com as tabelas de nome ou país. A referência nula é admitida. A comparação de tipos não prova pertencimento ao cadastro nem titularidade do objeto. O piloto não cria textos ou países.

A operação sem mudança retorna antes do gravador. Uma alteração reconfere o ID e o valor observado, chama 603 apenas uma vez e exige quatro bytes e releitura coincidente. Há uma janela de concorrência entre as leituras e a escrita. A conferência do valor esperado pelo hospedeiro não substitui uma transação. Não existe compensação automática de uma escrita parcial. A reversão pelo backup restaura o executável, sem alterar partidas.

## Ensaio isolado

O [hospedeiro x86](../tools/p02_x86.cs) usa 2.048 bytes privados e sentinelas nos endereços deslocados. O teste principal executa o 749 do piloto, verifica o bloco inteiro e desfaz a edição. A etapa de releitura usa uma instância nova e uma réplica de 747 sem as construções aninhadas e a resolução de texto. Na mesma réplica, 1233 termina após os quatro envios de identidade. Não se executou o salvamento integral de treinador.

Os [testes estruturais](../tests/test_p02.py) confrontam a matriz com o original, verificam os limites da intervenção e comparam todos os bytes restaurados. Para repetir na raiz com Python no PATH e FMRTE_EXE apontando para o original, use Windows PowerShell 5.1 de 64 bits.

```powershell
python -m unittest discover -s tests -p test_p02.py -v
& "$env:windir\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -File .\tools\p02_x86.ps1 -Original $env:FMRTE_EXE
```

A [execução Windows do commit 5650403](https://github.com/marcosvilhena87/FMRTE2008.patches/actions/runs/53338391190) aprovou 162 testes. O CLR x86 confirmou oito edições, oito repetições, oito reversões, oito releituras em ficha nova, oito controles de 1233 e 22 recusas. Foram verificados separadamente o veto à ficha híbrida completa, a ausência de envio sem mudança e a detecção de retorno integral sem efeito. A integração da seleção explícita à tela e a persistência após salvar e reabrir no FM continuam pendentes. Nenhuma partida foi modificada.
