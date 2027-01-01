# LLCC e MMRM na configuração do aparelho / Device-config review

## Português

A configuração preparada a partir do NX809J foi usada para recompilar os provedores `llcc-qcom` e `msm-mmrm` em ARM64. Os CRCs esperados dos módulos originais foram preservados nos planos. Os objetos do kernel geraram os CRCs por meio do Kbuild e do modpost. O MMRM usa também dois CRCs do objeto de relógio Qualcomm compilado de fontes fixadas.

| Módulo | Importações coincidentes | Exportações | Funções em bytes | Marcas KCFI compartilhadas |
| --- | --- | --- | --- | --- |
| llcc-qcom | 27/27 do kernel | 8/8 | 17/17 | 14/14 |
| msm-mmrm | 42/42 do kernel e 2/2 do relógio | 7/7 | 51/51 | 43/43 |

A comparação normalizada das seções de runtime coincidiu com o original. Duas compilações em diretórios distintos produziram arquivos completos idênticos para cada módulo após mapear os caminhos de origem. As seções de strings verificadas também coincidem. Os relatórios preservam os limites da comparação e os hashes de cada arquivo.

- [LLCC](../validation/llcc-qcom-device-config-20270101/)
- [MMRM](../validation/msm-mmrm-device-config-20270101/)
- [Fontes e planos de provedores](../references/nx809j-msm-eva-source-abi/provider-plan.json)
- [Fontes do relógio](../references/nx809j-partial-candidates/clk-qcom.json)
- [Preparação da configuração](kernel-config-device-review.md)

**Estado** As candidatas desta rodada estão sem assinatura e não foram instaladas. O `vermagic` produzido começa com `6.12.23-4k`, enquanto o original usa `6.12.23-maybe-dirty-4k`. A [análise de vermagic](module-vermagic-provenance.md) registra a comparação condicional no código histórico. O BTF não foi produzido nesta preparação. A equivalência integral dos arquivos originais e o comportamento físico de cache, relógio e retomada continuam sem comprovação. A revisão de dois CRCs do relógio não valida todo o provedor de relógio.

### Reprodução local

Use a árvore e a configuração verificadas descritas na preparação, a cadeia de ferramentas Android fixada e um diretório isolado de saída sem espaços ou parênteses. `STOCK_DIR` contém os módulos originais verificados. `NEW_DIR` deve existir e os nomes de saída abaixo devem ser novos.

~~~sh
python3 tools/prepare_device_config_crc_plans.py \
  --config "$ISOLATED_KERNEL_OUT/.config" --output "$NEW_DIR/plans"

python3 tools/build_kernel_import_crcs.py --serial-targets \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/llcc-qcom.ko" \
  --plan "$NEW_DIR/plans/llcc-kernel-crc-plan.json" \
  --output "$NEW_DIR/llcc-crcs.json"

python3 tools/build_kernel_import_crcs.py --serial-targets \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/msm-mmrm.ko" \
  --plan "$NEW_DIR/plans/mmrm-kernel-crc-plan.json" \
  --output "$NEW_DIR/mmrm-crcs.json"

for run in a b; do
  python3 tools/build_llcc_source_review.py \
    --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
    --stock "$STOCK_DIR/llcc-qcom.ko" --kernel-crcs "$NEW_DIR/llcc-crcs.symvers" \
    --plan "$NEW_DIR/plans/llcc-kernel-crc-plan.json" --output "$NEW_DIR/llcc-$run"
  python3 tools/build_mmrm_source_review.py \
    --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
    --stock-dir "$STOCK_DIR" --kernel-crcs "$NEW_DIR/mmrm-crcs.symvers" \
    --plan "$NEW_DIR/plans/mmrm-kernel-crc-plan.json" --output "$NEW_DIR/mmrm-$run"
done

python3 tools/verify_repeated_module_builds.py \
  --stock "$STOCK_DIR/llcc-qcom.ko" --first "$NEW_DIR/llcc-a/module/llcc-qcom.ko" \
  --second "$NEW_DIR/llcc-b/module/llcc-qcom.ko" --output "$NEW_DIR/llcc-repeat.json"
python3 tools/verify_repeated_module_builds.py \
  --stock "$STOCK_DIR/msm-mmrm.ko" --first "$NEW_DIR/mmrm-a/module/msm-mmrm.ko" \
  --second "$NEW_DIR/mmrm-b/module/msm-mmrm.ko" --output "$NEW_DIR/mmrm-repeat.json"
~~~

A opção serial evita disputas de arquivos temporários observadas ao compilar objetos compartilhados em paralelo. Os planos derivados alteram apenas o hash da configuração e registram os hashes dos planos de origem. Os CRCs esperados permanecem os mesmos.

## English

The device-derived configuration was used to build ARM64 LLCC and MMRM candidates. All 27 LLCC imports and all 44 MMRM imports matched the original CRCs. MMRM uses 42 kernel CRCs and two CRCs generated from the pinned Qualcomm clock source object. All 8 and 7 exports, 17 and 51 raw function bodies, and 14 and 43 shared KCFI tags matched respectively. Normalized runtime comparisons matched stock. Two separate build directories produced identical full files after source-path mapping.

The candidates remain unsigned and uninstalled in this round. The generated vermagic is `6.12.23-4k` and stock uses `6.12.23-maybe-dirty-4k`. BTF was unavailable. Full stock-file equivalence, physical cache and clock operation, and resume remain unverified. The two clock CRCs do not validate the complete clock provider. The reports and reproduction commands above retain the evidence.

## BTF e identidade no aparelho · 01/01/2027 / Runtime BTF and identity

O [LLCC](../validation/llcc-live-build-id-20270101.json) está ativo com o Build ID original. O inventário situa o arquivo original em vendor_boot. O [MMRM](../validation/mmrm-live-build-id-20270101.json) está ativo com o Build ID da candidata assinada anteriormente, e o hash do arquivo em vendor_dlkm coincide com o relatório daquela instalação. Essa identidade é da candidata anterior, não da nova compilação.

A comparação com o BTF do kernel em execução encontrou [13 layouts compartilhados no LLCC](../validation/llcc-runtime-btf-20270101.json) e [12 no MMRM](../validation/mmrm-runtime-btf-20270101.json). Duas cópias de cada módulo com BTF dividido foram idênticas. Os hashes são `888b2c2de2d2d9784bad95b719812d8f372755c820389b50993d60cda61a51df` e `b4373f4109c6ca819b75d7615aa091fb0165a86bd3035d3469e0108fac5aeaf5`. As [seções LLCC](../validation/llcc-btf-runtime-comparison-20270101.json) e [MMRM](../validation/mmrm-btf-runtime-comparison-20270101.json) permaneceram equivalentes às respectivas candidatas sem BTF na comparação normalizada.

As novas candidatas continuam locais, sem assinatura ou instalação. Os tipos privados, a aceitação pelo kernel e as funções físicas ainda exigem validação. O LLCC em vendor_boot requer um plano de recuperação específico antes de qualquer ensaio.

**English.** LLCC's live ID matches stock. MMRM's live ID and vendor file hash match an earlier signed candidate. The newly built candidates matched 13 and 12 selected shared layouts respectively, and produced reproducible split BTF. No new device installation occurred. Private ABI and hardware validation remain pending.
