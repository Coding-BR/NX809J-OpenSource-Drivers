# SM8850 · Fontes e conferência / Sources and verification

## Português

Usamos a revisão [OnePlusOSS d56830f69fa7](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2) para os quatro módulos abaixo. Os oito arquivos conferem byte a byte com os objetos Git da revisão. Os cabeçalhos e os arquivos C preservam os avisos originais. A compilação usa os Makefiles locais. A assinatura Coding-BR identifica a compilação e preserva a autoria dos fontes.

| Arquivo usado / File used | Licença / License | Git blob | SHA-256 |
|---|---|---|---|
| [drivers/qti_dynamic_hw_trip/qti_dynamic_hw_trip.c](../../drivers/qti_dynamic_hw_trip/qti_dynamic_hw_trip.c) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/thermal/qcom/qti_dynamic_hw_trip.c) | GPL-2.0-only | `24e4af4ef530621c0f20cbb22ce00ca4ecf6c532` | `25651921328f59e39d5f32497f3304b036aa77965b91fd72422cb17647257d6c` |
| [drivers/qti_dynamic_hw_trip/include/linux/ipc_logging.h](../../drivers/qti_dynamic_hw_trip/include/linux/ipc_logging.h) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/ipc_logging.h) | GPL-2.0-only | `1f2ce20f1992077f3cbde44b4e178e4920c67bd1` | `bd844816a83ec14c872fa3cfe74f4f1c906ea81a27f255b20c6e3bf36d76fd72` |
| [drivers/qti_dynamic_hw_trip/include/linux/qcom_scmi_vendor.h](../../drivers/qti_dynamic_hw_trip/include/linux/qcom_scmi_vendor.h) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/qcom_scmi_vendor.h) | GPL-2.0-only | `440a08a5e55c30699794618677025dd7bf7f5214` | `d4f38b98f96b8a82f11dafad55e5fdee81568c8c698473388cd41ad13324e08b` |
| [drivers/qcom_voltage_adj/qcom_voltage_adj.c](../../drivers/qcom_voltage_adj/qcom_voltage_adj.c) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/qcom_voltage_adj.c) | GPL-2.0-only | `3c39ad77dddae6446b0b802776ac4fccad24a3f4` | `70aa58c63b46188a6750acb79519f57e72ea834eabbb502e15259dd4d3e90034` |
| [drivers/qcom_voltage_adj/include/soc/qcom/qcom_voltage_adj.h](../../drivers/qcom_voltage_adj/include/soc/qcom/qcom_voltage_adj.h) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/soc/qcom/qcom_voltage_adj.h) | GPL-2.0-only | `d0a1177cf8f7873c6db8a0c3f4bac80f8c34b8c8` | `94f63830352390e1b6ebfd9dc5b8227d13e275e31292bf330f9060b86cf63cd2` |
| [drivers/leds_qcom_lpg/leds-qcom-lpg.c](../../drivers/leds_qcom_lpg/leds-qcom-lpg.c) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/leds/rgb/leds-qcom-lpg.c) | GPL-2.0-only | `9261dfe3320354ca543fc7e8fd7c9a4d5747d9b0` | `5b7e9558f69ed3f35ca6d31fb81591ec07d686074403b2b930a48a01e14a7183` |
| [drivers/qcom_edac/qcom_edac.c](../../drivers/qcom_edac/qcom_edac.c) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/edac/qcom_edac.c) | GPL-2.0 | `a4299f761d5cc2f702ce6d3fe58ad9066a9f770e` | `c3f63b4765e82fd46680c7fcb87fc70c00eebc870ab0439daa64c8375b3470bc` |
| [drivers/qcom_edac/include/linux/soc/qcom/llcc-qcom.h](../../drivers/qcom_edac/include/linux/soc/qcom/llcc-qcom.h) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/soc/qcom/llcc-qcom.h) | GPL-2.0 | `f97f01ff3fe4fad92205ac4e6c1e8a3e03091765` | `b18b40e8baafe2b1eb729fc161be6febf068afb0ad767c6691f97ea46bab5f80` |

A [coleta de referência](device-reference.json) registra o SHA-256 em `vendor_dlkm`, o Build ID ativo e os provedores indicados por `holders`. A consulta com root registrou apenas nomes e provedores dos quatro símbolos térmicos. As seções de exportação confirmaram a classe de cada provedor. O [preparo da tabela](../../tools/prepare_thermal_providers.py) corrige o provedor e a classe sem alterar CRCs. A linha de dependências volta a conter `qcom_scmi_client,qcom_ipc_logging`. A tabela diagnóstica usada como entrada tem SHA-256 `fd1105bc91b11556d67e44a3c6b0d5ec20c1743341e1860e7af2a66b9cbc2e11`.

Usamos o kernel preparado do NX809J, Clang Android 12833971, Python 3.12, pyelftools 0.33 e Unicorn 2.1.2. A compilação local recebe os CRCs importados da tabela diagnóstica. O arquivo completo `Module.symvers` do kernel e o `vmlinux` para BTF estavam ausentes. Os CRCs importados são um teste de consistência. Os dois CRCs exportados pelo driver de tensão foram gerados pelo Kbuild, excluídos previamente da entrada.

## English

All eight files match the Git blobs of the pinned OnePlusOSS revision. Local Makefiles build the modules and the Coding-BR certificates identify the signed builds. The [read-only reference](device-reference.json) records file hashes, active build IDs and dependency owners. A root query identified the owners of four thermal imports. The [provider preparation step](../../tools/prepare_thermal_providers.py) preserves CRCs and restores owner names and export classes.

The local builds use the prepared NX809J kernel, Android Clang 12833971, Python 3.12, pyelftools 0.33 and Unicorn 2.1.2. Import CRCs come from a diagnostic symbol table, so they check consistency only. The complete kernel symbol table and the vmlinux image required for BTF were unavailable. Kbuild independently generated both voltage export CRCs after their removal from the input.

## Reprodução / Reproduction

Configure `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `TEST_PYTHON`, `STOCK_DIR` e `WORK` no ambiente. Use diretórios novos. / Export these paths before running. Use new output directories.

~~~sh
set -eu
module=qti_dynamic_hw_trip
stock="$STOCK_DIR/$module.ko"
script=$(printf '%s' "$module" | tr '-' '_')
slug=$(printf '%s' "$module" | tr '_' '-')
for run in a b
do
  STOCK="$stock" OUT="$WORK/$module-$run" bash "tools/build_$script.sh"
done
cmp "$WORK/$module-a/module/$module.ko" "$WORK/$module-b/module/$module.ko"
~~~

Outros valores / Other values · `qcom_voltage_adj`, `leds-qcom-lpg`, `qcom_edac`.

A etapa opcional exige uma chave local e o certificado correspondente. / The optional signature check requires a local key and matching certificate.

~~~sh
"$TEST_PYTHON" tools/sign_sensor_candidate.py --input "$WORK/$module-a/module/$module.ko" \
  --output "$WORK/$module-signed.ko" --key "$KEY" --cert "$CERT" \
  --sign-file "$KERNEL_OUT/scripts/sign-file"
"$TEST_PYTHON" tools/audit_sm8850_rebuild.py --stock "$stock" \
  --candidate "$WORK/$module-signed.ko" --certificate "$CERT" \
  --unsigned "$WORK/$module-a/module/$module.ko" "$WORK/$module-b/module/$module.ko" \
  --out "$WORK/$module-reports"
~~~

[Manifesto / Manifest](sources.json) · [Inventário / Inventory](../../inventory/reconstruction-status.md)
