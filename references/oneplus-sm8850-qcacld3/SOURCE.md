# QCACLD3 · Fontes / Sources

## Português

Base pública [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/wlan), revisão `4c03af1d6d462b9573a7a9f85b983c6bae49497a`. A versão de referência é `AU_TECHPACK_WLAN.LA.2.0.R3.00.00.00.000.037`. O manifesto registra os identificadores Git das árvores de QCACLD, código comum, interfaces de firmware, cabeçalhos da plataforma e IPA. Os avisos de licença dos arquivos alterados estão registrados no manifesto e em [NOTICE](NOTICE). O Kbuild não contém aviso próprio.

O perfil `canoe_gki_peach-v2` é uma hipótese de trabalho para o NX809J. O código exato usado pela ZTE permanece desconhecido. O [patch local](compatibility.patch) corrige a expansão de configurações WLM sem a opção OnePlus, compara o valor T2LM com o enumerador do tipo correspondente e inclui a declaração de IOMMU. O patch também condiciona duas flags específicas da OnePlus no Kbuild, aplicadas incondicionalmente devido a comentários de Make.

O binário original contém `qdf_iommu_domain_get_attr` e importa `qcom_iommu_get_mappings_configuration`. A candidata habilita os caminhos correspondentes no módulo com flags locais de compilação. Os cabeçalhos Qualcomm vêm da [revisão CNSS2 registrada](../oneplus-sm8850-cnss2/manifest.json). A configuração do kernel em execução informa `CONFIG_ARM_SMMU` desabilitado. O modo passthrough OnePlus foi desabilitado porque o original não importa os símbolos Wonder. As flags do módulo são uma hipótese para reproduzir o caminho observado e precisam ser verificadas na comparação.

## English

Public [OnePlus SM8850 source](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/wlan), pinned to `4c03af1d6d462b9573a7a9f85b983c6bae49497a`. The reference release is `AU_TECHPACK_WLAN.LA.2.0.R3.00.00.00.000.037`. The manifest records Git tree IDs for QCACLD, common code, firmware interfaces, platform headers and IPA. Each upstream file retains its own license notice.

The `canoe_gki_peach-v2` profile is a working hypothesis for NX809J. ZTE's exact source remains unknown. The [local patch](compatibility.patch) handles WLM configuration expansion without the OnePlus option, compares T2LM against the corresponding enum and includes the IOMMU declaration. It also makes two OnePlus-specific Kbuild flags conditional, as the original Make comments left them enabled unconditionally.

The original binary contains `qdf_iommu_domain_get_attr` and imports `qcom_iommu_get_mappings_configuration`. Local module build flags select the corresponding paths. The running kernel configuration reports `CONFIG_ARM_SMMU` disabled. The OnePlus passthrough mode is disabled because the original does not import the Wonder symbols. The module flags are inferred from the observed path and require comparison. Qualcomm headers are from the [recorded CNSS2 source](../oneplus-sm8850-cnss2/manifest.json).

O suporte WALT para consulta de CPUs foi habilitado pelas importações do original. / WALT CPU query support was enabled based on the original imports.

O patch condiciona os eventos específicos da OnePlus e acrescenta a leitura experimental de `wifimac.dat`, observada em `hdd_update_mac_config` no original. O parser é mais restritivo para entradas malformadas. / The patch gates OnePlus-specific events and adds an experimental read of `wifimac.dat` observed in the original `hdd_update_mac_config`. The parser is stricter for malformed input.
