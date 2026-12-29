# qcom_soc_wdt

## Português

**Estado parcial.** A candidata compilada coincide com o original em 9/9 funções, layout normalizado e seções comparadas. As 11 versões de importação coincidem, incluindo `module_layout`. Sete CRCs foram gerados pelo Kbuild a partir do kernel local. Os quatro CRCs de `qcom_wdt_core` vieram do módulo original verificado por SHA-256. A implementação e os tipos exportados desse núcleo ainda precisam ser reconstruídos e verificados.

A fonte Qualcomm de Android 5.15 foi obtida do [kernel/msm](https://android.googlesource.com/kernel/msm/+/603278d412c33acb62666bf8e09ccfc0b8732165/drivers/soc/qcom/qcom_soc_wdt.c). O cabeçalho foi ajustado para a assinatura de remoção do kernel 6.12 e para excluir os campos de estatísticas IRQ quando desativados. A declaração de licença do módulo foi alinhada à original. O [manifesto](../references/nx809j-watchdog/qcom_soc_wdt.json) registra fontes, hashes e alterações. A [fonte do núcleo](../references/nx809j-watchdog/reviewed/sources.json) permanece em análise. A tentativa de compilação revelou diferenças de APIs e estruturas.

[Relatório](../validation/qcom-soc-wdt-candidate.json) · [Funções](../validation/qcom-soc-wdt-functions.json) · [Layout](../validation/qcom-soc-wdt-layout.json) · [Seções](../validation/qcom-soc-wdt-runtime.json)

Para reproduzir com o kernel e ferramentas preparados, execute

```sh
python3 tools/build_qcom_soc_wdt_diagnostic.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-dir "$VENDOR_BOOT" --output /caminho/novo/watchdog
```

O Python precisa de pyelftools. A compilação usa uma cópia privada do diretório de saída do kernel. Nenhum módulo foi instalado ou carregado.

## English

**Partial.** All nine functions and the normalized layout match offline. Eleven import versions match, including `module_layout`. Seven CRCs are source-built and four come from the verified stock `qcom_wdt_core` module. The core implementation and exported types remain unverified. The source manifest records the pinned Qualcomm donor and target-specific changes. No device installation or loading occurred.

## Núcleo compartilhado / Shared core

A [fonte Qualcomm do núcleo](../references/nx809j-watchdog/reviewed/sources.json) foi adaptada em um ensaio separado. O resultado compila e 9 nomes de função coincidem em bytes e chamadas externas diretas entre os 22 nomes comparados. O original inclui `zte_set_wdt_trigger_flag` e usa `zte_ramdisk_reboot_write`, ausentes no código doador. Os caminhos de bite, interrupções e suspensão ainda precisam de reconstrução. Os CRCs de importação desse ensaio vieram do original. A configuração de tempos foi inferida das instruções do original, com pet de 9.360 ms e bark de 11.000 ms.

[Relatório](../validation/qcom-wdt-core-diagnostic.json) · [Funções](../validation/qcom-wdt-core-functions.json)

```sh
python3 tools/build_qcom_wdt_core_diagnostic.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-dir "$VENDOR_BOOT" --output /caminho/novo/core-diagnostic
```

The adapted core compiles for diagnosis. Nine function names match across 22 names in the comparison. The ZTE hooks and several control paths remain unresolved. Stock import CRCs and inferred configuration were used. No device testing occurred.
