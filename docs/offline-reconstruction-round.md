# Reconstrução offline / Offline reconstruction

[Português](#português) · [English](#english)

## Português

Nenhum módulo foi instalado ou carregado no smartphone nesta rodada. O painel físico mantém 18 variantes Coding-BR ativas conforme a última coleta registrada. Os três candidatos abaixo existem apenas como builds locais.

| Candidato | Evidência local | Limite |
|---|---|---|
| [qcom-rng](qcom-rng-reconstruction.md) | 26/26 CRCs de importação e versão, 12/12 funções com bytes iguais, seções e relocações selecionadas coincidentes, 10 cenários simulados | Entropia e aceitação pelo kernel sem teste |
| [phy-qcom-eusb2-repeater](phy-qcom-eusb2-repeater-reconstruction.md) | 21/21 CRCs, 7/7 funções iguais, 7 objetos de `.rodata` iguais, 10 verificações simuladas | Ordem dos objetos em `.rodata` diferente; USB físico sem teste |
| [phy-generic](phy-generic-reconstruction.md) | 32/32 CRCs, 5/5 CRCs de exportação, 13/14 funções iguais, argumentos de registro equivalentes em emulação | Código de uma função e dados de desenrolamento diferentes; restante do ciclo físico sem teste |

As comparações cobrem seções selecionadas e relocações resolvidas por símbolo. As diferenças de metadados e depuração são esperadas. A igualdade de CRCs de importação foi obtida usando a tabela diagnóstica existente de módulos originais. Isso não comprova a aceitação pelo kernel. [Resultados da rodada](../validation/offline-source-review.json) · [Registro de fontes e validações](driver-validation-log.md).

### Pesquisa de fontes

- [Fontes Linux 6.12.23 examinadas](../references/linux-v6.12.23-review/sources.json) incluem URL, licença, revisão, hash e caminho local. Os arquivos dos três candidatos têm registros individuais nas respectivas pastas de referências.
- [Versões posteriores examinadas](../references/linux-later-review/sources.json) incluem snapshots de 6.13 a 6.18 para CoreSight, sensor térmico e informações PIL. Foram consultadas para comparação e não foram incorporadas aos candidatos.
- A rodada produziu 11 builds experimentais e uma falha de compilação/modpost. CoreSight e o sensor térmico apresentam funções e dependências diferentes. `qcom_pil_info` tem exportações presentes no original e ausentes na fonte 6.12.23. `nb7vpq904m` encontrou símbolos Type-C indefinidos no ambiente preparado. As causas e diferenças restantes constam no JSON.
- O binário original de `phy-generic` foi analisado com Ghidra por meio do REA. A função `usb_phy_generic_register` monta os dados e chama `platform_device_register_full`. A emulação compara os campos enviados à chamada com uma pilha preenchida e intercepta a função do kernel. O retorno inferido pelo decompilador não estabelece o tipo original. A evidência local está em `.build/offline-batch-research/rea-phy-generic-evidence.json`, registro `ev_5b554c0a14254bb138f36ecd02514cf6769338ee903f71bedab4ff3d47769624`. O hash do binário está no relatório do candidato.

### Próximas etapas

Priorizar fontes que correspondam aos símbolos e CRCs de cada original. Para diferenças de configuração, reconstruir o ambiente de compilação. Para funções adicionais do fabricante, procurar revisões e árvores compatíveis e revisar o binário. Registrar cada diferença ainda sem explicação. Qualquer ensaio físico exige autorização específica.

## English

No module was installed or loaded on the phone in this round. The physical dashboard retains 18 active Coding-BR variants from the last recorded snapshot. The three candidates above are local builds only.

The RNG and eUSB2 candidates passed the selected local runtime comparisons. The eUSB2 read-only objects are reordered. The generic PHY has one differently generated function whose registration arguments matched in scoped emulation. Its unwind data also differs. Hardware behavior and kernel acceptance remain untested.

The [source manifests](../references/linux-v6.12.23-review/sources.json) and [later-version snapshots](../references/linux-later-review/sources.json) identify sources used or reviewed. The [review results](../validation/offline-source-review.json) retain rejected builds and unresolved differences. Continue by matching original symbols and configuration, then researching vendor changes where needed. A physical trial requires specific authorization.
