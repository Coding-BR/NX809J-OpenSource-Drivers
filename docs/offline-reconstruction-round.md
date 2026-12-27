# Reconstrução offline / Offline reconstruction

[Português](#português) · [English](#english)

## Português

Nenhum módulo foi instalado ou carregado no smartphone nesta rodada. O painel físico mantém 18 variantes Coding-BR ativas conforme a última coleta registrada. Os onze candidatos abaixo existem apenas como builds locais.

| Candidato | Evidência local | Limite |
|---|---|---|
| [leds-qcom-lpg](leds-qcom-lpg-reconstruction.md) | 38/38 CRCs, 23/24 funções iguais, retorno comparado por fluxo de controle | Desenrolamento diferente e LEDs físicos sem teste |
| [qcom_pd_mapper](qcom-pd-mapper-reconstruction.md) | 31/31 CRCs, 8/8 funções iguais, 5 verificações simuladas | Integração QMI sem teste |
| [qcom_pdr_msg](qcom-pdr-msg-reconstruction.md) | 2/2 entradas de versão, 12/12 exportações, 12 esquemas verificados | Módulo de dados, integração QMI sem teste |
| [btpower](btpower-reconstruction.md) | 97/97 CRCs, 2/2 exportações, 55/55 funções iguais, 7 verificações simuladas | ABI CNSS e pinctrl pendente |
| [governor_msm_adreno_tz](governor-msm-adreno-tz-reconstruction.md) | 34/34 CRCs, 1/1 exportação, 14/14 funções iguais, 5 verificações simuladas | ABI SCM/QTEE pendente, dois números de linha normalizados |
| [governor_gpubw_mon](governor-gpubw-mon-reconstruction.md) | 15/15 CRCs, 9/9 funções iguais, 8 verificações simuladas | Votação real da GPU sem teste |
| [msm_ext_display](msm-ext-display-reconstruction.md) | 20/20 CRCs, 4/4 exportações, 10/10 funções iguais, 12 verificações simuladas | Tela externa física sem teste |
| [btfm_slim_codec](btfm-slim-codec-reconstruction.md) | 38/38 CRCs, 35/35 funções iguais, dados normalizados e 256 entradas de teste | Declaração da API SLIM e ABI do kernel exigem revisão |
| [qcom-rng](qcom-rng-reconstruction.md) | 26/26 CRCs de importação e versão, 12/12 funções com bytes iguais, seções e relocações selecionadas coincidentes, 10 cenários simulados | Entropia e aceitação pelo kernel sem teste |
| [phy-qcom-eusb2-repeater](phy-qcom-eusb2-repeater-reconstruction.md) | 21/21 CRCs, 7/7 funções iguais, 7 objetos de `.rodata` iguais, 10 verificações simuladas | Ordem dos objetos em `.rodata` diferente; USB físico sem teste |
| [phy-generic](phy-generic-reconstruction.md) | 32/32 CRCs, 5/5 CRCs de exportação, 13/14 funções iguais, argumentos de registro equivalentes em emulação | Código de uma função e dados de desenrolamento diferentes; restante do ciclo físico sem teste |

As comparações cobrem seções selecionadas e relocações resolvidas por símbolo. As diferenças de metadados e depuração são esperadas. A igualdade de CRCs de importação foi obtida usando a tabela diagnóstica existente de módulos originais. Isso não comprova a aceitação pelo kernel. [Resultados da rodada](../validation/offline-source-review.json) · [Registro de fontes e validações](driver-validation-log.md).

### Pesquisa de fontes

- [Fontes Linux 6.12.23 examinadas](../references/linux-v6.12.23-review/sources.json) incluem URL, licença, revisão, hash e caminho local. Os arquivos dos três candidatos têm registros individuais nas respectivas pastas de referências.
- [Versões posteriores examinadas](../references/linux-later-review/sources.json) incluem snapshots de 6.13 a 6.18 para CoreSight, sensor térmico e informações PIL. Foram consultadas para comparação e não foram incorporadas aos candidatos.
- A rodada produziu 11 builds experimentais e uma falha de compilação/modpost. CoreSight e o sensor térmico apresentam funções e dependências diferentes. `qcom_pil_info` tem exportações presentes no original e ausentes na fonte 6.12.23. `nb7vpq904m` encontrou símbolos Type-C indefinidos no ambiente preparado. As causas e diferenças restantes constam no JSON.
- O binário original de `phy-generic` foi analisado com Ghidra por meio do REA. A função `usb_phy_generic_register` monta os dados e chama `platform_device_register_full`. A emulação compara os campos enviados à chamada com uma pilha preenchida e intercepta a função do kernel. O retorno inferido pelo decompilador não estabelece o tipo original. A evidência local está em `.build/offline-batch-research/rea-phy-generic-evidence.json`, registro `ev_5b554c0a14254bb138f36ecd02514cf6769338ee903f71bedab4ff3d47769624`. O hash do binário está no relatório do candidato.

### Fontes do fornecedor

A [árvore pública NX809J](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036) foi comparada à cópia local. O [scanner](../tools/find_vendor_sources.py) encontrou [seis nomes coincidentes](../validation/nx809j-vendor-source-leads.json). A coincidência de nomes serve como pista. O Kbuild de `btfm_slim_codec` usa três unidades C diferentes do arquivo homônimo.

Os relatórios de [Bluetooth](btpower-reconstruction.md), [Adreno TZ](governor-msm-adreno-tz-reconstruction.md), [GPU](governor-gpubw-mon-reconstruction.md), [tela](msm-ext-display-reconstruction.md) e [SLIMbus](btfm-slim-codec-reconstruction.md) registram builds derivados dessa árvore. Para SLIMbus, o cabeçalho público acrescenta a declaração ausente no original local. A ABI do kernel ainda exige confirmação.

As [fontes do fornecedor revisadas](../references/nx809j-vendor-review/sources.json) incluem o arquivo local de `governor_msm_adreno_tz`, `btpower`, `msm_hw_fence` e o arquivo homônimo de `btfm_slim_codec`. O candidato `btpower` usa uma declaração CNSS inferida e um cabeçalho pinctrl histórico. A ABI exige confirmação. O governador TZ foi compilado com declarações de [SCM](https://android.googlesource.com/kernel/msm/+/09e6f5604512255af760fd9178bc110dd9425b47/include/linux/qcom_scm.h) e [QTEE](https://android.googlesource.com/kernel/msm/+/f120c6c609d844320043e04a841c97bcced252f4/include/soc/qcom/qtee_shmbridge.h) históricas. A ABI ainda não foi validada para o NX809J.

O [levantamento de builds do kernel](../references/nx809j-common-build-review/sources.json) registra dez tentativas locais e as diferenças de versões e funções. O mapeador foi ajustado pela tabela ELF. O módulo de mensagens contém dados exportados e nenhuma função própria. / The [kernel build review](../references/nx809j-common-build-review/sources.json) records ten local attempts and their version and function differences. The mapper table was adapted from the original ELF. The messages module contains exported data and no functions of its own.

A [pesquisa adicional de versões](../references/nx809j-common-history-review/SOURCE.md) registrou 28 builds de sete módulos. Nenhum atingiu correspondência completa de funções e CRCs. / The [additional version review](../references/nx809j-common-history-review/SOURCE.md) recorded 28 builds of seven modules. None matched all functions and CRCs.

### Próximas etapas

Priorizar fontes que correspondam aos símbolos e CRCs de cada original. Para diferenças de configuração, reconstruir o ambiente de compilação. Para funções adicionais do fabricante, procurar revisões e árvores compatíveis e revisar o binário. Registrar cada diferença ainda sem explicação. Qualquer ensaio físico exige autorização específica.

## English

No module was installed or loaded on the phone in this round. The physical dashboard retains 18 active Coding-BR variants from the last recorded snapshot. The eleven candidates above are local builds only.

The GPU bandwidth and external display candidates passed selected comparisons. The Adreno TZ, Bluetooth power and SLIMbus candidates need kernel ABI review. The LPG candidate uses Linux v6.15, with one return block checked by instruction and branch mapping. Unwind bytes remain unvalidated. Adreno TZ matched all 14 function byte sequences after normalizing two allocation-tag line numbers in the section comparison. The RNG and eUSB2 candidates passed the selected local runtime comparisons. The eUSB2 read-only objects are reordered. The generic PHY has one differently generated function whose registration arguments matched in scoped emulation. Its unwind data also differs. Hardware behavior and kernel acceptance remain untested.

The [source manifests](../references/linux-v6.12.23-review/sources.json) and [later-version snapshots](../references/linux-later-review/sources.json) identify sources used or reviewed. The [review results](../validation/offline-source-review.json) retain rejected builds and unresolved differences. Continue by matching original symbols and configuration, then researching vendor changes where needed. A physical trial requires specific authorization.
