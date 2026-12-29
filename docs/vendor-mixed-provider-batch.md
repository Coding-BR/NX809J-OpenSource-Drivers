# Candidatas de vendor_dlkm e provedores

As sete candidatas abaixo coincidiram em funções, seções normalizadas, CRCs e metadados comparados. Os manifestos contêm revisões, hashes, dependências e opções de compilação.

| Módulo | Funções | CRCs de importação | Dependências de módulos |
|---|---:|---:|---|
| [qcom-pon](../references/nx809j-vendor-candidates/qcom-pon.json) | 4/4 | 11/11 | reboot-mode |
| [spmi-pmic-arb-debug](../references/nx809j-vendor-candidates/spmi-pmic-arb-debug.json) | 9/9 | 33/33 | nenhuma |
| [qti-ocp-notifier](../references/nx809j-vendor-candidates/qti-ocp-notifier.json) | 8/8 | 23/23 | IPC parcial |
| [llcc_heuristics](../references/nx809j-vendor-candidates/llcc_heuristics.json) | 6/6 | 11/11 | SCMI |
| [qti_dynamic_hw_trip](../references/nx809j-vendor-candidates/qti_dynamic_hw_trip.json) | 6/6 | 16/16 | SCMI e IPC parcial |
| [qcom-i2c-pmic](../references/nx809j-vendor-candidates/qcom-i2c-pmic.json) | 16/16 | 39/39 | regmap compilado de fonte |
| [qcom-amoled-regulator](../references/nx809j-vendor-candidates/qcom-amoled-regulator.json) | 22/22 | 23/23 | debug-regulator |

A compilação habilita as opções de configuração necessárias para obter as chamadas observadas no original. Os CRCs de módulos são gerados a partir dos provedores declarados. Os provedores parciais continuam identificados nos relatórios. Nenhuma candidata foi instalada ou testada no aparelho.

## Reprodução

Use um diretório de saída novo, Clang Android r536225, kmod e Python com pyelftools. Configure as variáveis abaixo para os caminhos locais preparados.

~~~sh
CANDIDATE_SCOPE=vendor VENDOR_DLK=/path/verified-vendor \
VENDOR_BOOT=/path/full_vendor_boot BOOT_MANIFEST=/path/FULL_VENDOR_BOOT_MANIFEST.json \
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
TEST_PYTHON=/path/venv/bin/python OUT=/path/new-output \
bash tools/build_boot_candidate.sh qcom-pon
~~~

O suporte a provedores de `vendor_dlkm` foi conferido com as exportações de [pcie-pdc](../references/nx809j-vendor-candidates/pcie-pdc.json). O original é verificado pelo hash do inventário antes da compilação.

## English

Seven vendor candidates matched functions, normalized sections, CRCs and compared metadata offline. Module providers are compiled from pinned sources and partial dependencies remain marked. No candidate was installed or tested on hardware.

## qti_btl

A [candidata qti_btl](../references/nx809j-vendor-candidates/qti_btl.json) coincidiu em 14/14 funções, 17/17 CRCs de importação e seções normalizadas. A exportação de hwmon foi gerada a partir da fonte registrada. [Relatório](../validation/vendor-qti_btl-candidate.json). Sem instalação ou teste no aparelho.

The qti_btl candidate matched 14/14 functions, 17/17 import CRCs and normalized sections offline. Its hwmon export was built from the recorded source. No device testing occurred.

## slc_perfmon

A [candidata slc_perfmon](../references/nx809j-vendor-candidates/slc_perfmon.json) coincidiu em 16/16 funções, 43/43 CRCs de importação e seções normalizadas. A fonte OnePlusOSS apresentou correspondência após a comparação com LineageOS. A exportação de qcom_scmi_client foi compilada de fonte. [Relatório](../validation/vendor-slc_perfmon-candidate.json). Sem instalação ou teste no aparelho.

The OnePlusOSS slc_perfmon candidate matched 16/16 functions, 43/43 import CRCs and normalized sections offline, using source-built qcom_scmi_client exports. No device testing occurred.
