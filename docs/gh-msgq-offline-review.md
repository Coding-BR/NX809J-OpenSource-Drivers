# gh_msgq · revisão offline / offline review

## Configuração do aparelho · 2027-01-01 / Device configuration

Duas compilações ARM64 com a [configuração revisada](kernel-config-device-review.md) produziram arquivos completos idênticos. Coincidem 24/24 CRCs de importação gerados de fonte, 7/7 exportações, 13/13 corpos brutos e 12/12 marcas KCFI compartilhadas. A comparação normalizada de runtime e as strings verificadas também coincidem. O `vermagic` da candidata difere do original. A [análise de versão](module-vermagic-provenance.md) registra o comportamento condicional da fonte histórica. Sem assinatura ou instalação nesta rodada. A comunicação física com o hipervisor permanece sem teste.

Two ARM64 builds produced identical full files. All 24 source-generated import CRCs, seven exports, 13 raw function bodies and 12 shared KCFI tags match. Normalized runtime and checked string sections match. Candidate vermagic differs from stock. No signing or installation occurred in this round. Physical hypervisor communication remains untested.

[Evidências / Evidence](../validation/gh-msgq-device-config-20270101/)

Para reproduzir com a configuração revisada, use `tools/prepare_device_config_crc_plans.py` com `--config "$ISOLATED_KERNEL_OUT/.config"` e uma pasta nova em `--output`. Nos comandos abaixo, passe o plano gerado `gh-msgq-kernel-crc-plan.json` ao gerador de CRCs e ao construtor com `--plan`. Use `--serial-targets` no gerador para evitar disputas de arquivos temporários do Kbuild. O mapeamento de caminhos usa `-ffile-prefix-map`.

For the device configuration, generate the plan using `tools/prepare_device_config_crc_plans.py` with `--config "$ISOLATED_KERNEL_OUT/.config"` and a new output directory. Pass the generated `gh-msgq-kernel-crc-plan.json` using `--plan` to both the CRC generator and the builder. Use `--serial-targets` for the CRC generator. Source paths use `-ffile-prefix-map`.

## Português

O provedor Gunyah `gh_msgq` foi compilado duas vezes para ARM64. Os 24 CRCs importados vieram de 13 objetos do kernel e coincidem com o original. As sete exportações, os 13 corpos brutos e as 12 marcas KCFI coincidem. O runtime normalizado coincide com o original e entre as compilações.

O primeiro ensaio divergiu nos caminhos de arquivo incorporados pelo compilador. O mapeamento para o caminho original resolveu a diferença. Os [relatórios](../validation/gh-msgq-20261231/) registram a comparação final.

A candidata não foi assinada nem instalada. Comunicação com o hipervisor e interrupções permanecem sem teste físico.

## English

The Gunyah `gh_msgq` provider was built twice for ARM64. All 24 import CRCs were generated from 13 kernel objects and match stock. Seven exports, 13 raw function bodies and 12 KCFI tags match. Normalized runtime matches stock and the second build.

The first build differed in compiler-embedded filenames. Mapping them to the stock source path resolved the difference. The [reports](../validation/gh-msgq-20261231/) retain the final comparison.

The candidate was neither signed nor installed. Hypervisor communication and interrupts remain physically untested.

## Reprodução / Reproduction

Use an isolated kernel build, ARM64 Clang, Python with pyelftools and modprobe. Use a new output directory without spaces or parentheses.

~~~sh
python3 tools/build_kernel_import_crcs.py \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/gh_msgq.ko" \
  --plan references/nx809j-msm-eva-source-abi/gh-msgq-kernel-crc-plan.json \
  --output "$NEW_DIR/gh-msgq-kernel-crcs.json"

python3 tools/build_kernel_only_provider_review.py --provider gh_msgq \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/gh_msgq.ko" --kernel-crcs "$NEW_DIR/gh-msgq-kernel-crcs.symvers" \
  --output "$NEW_DIR/gh-msgq-build-a"

python3 tools/build_kernel_only_provider_review.py --provider gh_msgq \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/gh_msgq.ko" --kernel-crcs "$NEW_DIR/gh-msgq-kernel-crcs.symvers" \
  --output "$NEW_DIR/gh-msgq-build-b"

python3 tools/compare_module_runtime.py \
  --stock "$NEW_DIR/gh-msgq-build-a/module/gh_msgq.ko" \
  --candidate "$NEW_DIR/gh-msgq-build-b/module/gh_msgq.ko" --codetag-lines
~~~

## BTF e identidade em execução · 01/01/2027 / Runtime BTF and identity

O [Build ID ativo](../validation/gh-msgq-live-build-id-20270101.json) coincide com o original. O inventário lista `gh_msgq` em `vendor_boot`, sem arquivo correspondente em `vendor_dlkm`. A origem exata da carga não é demonstrada apenas pelo Build ID.

O [relatório BTF](../validation/gh-msgq-runtime-btf-20270101.json) compara três layouts compartilhados com o BTF do kernel em execução. Duas cópias locais com BTF dividido geraram o mesmo ELF, SHA-256 `63f61db739a3add127fe1186fbab5bbf0414aa15a13db940f3eb0e10f381ea30`. O [código e as relocações relevantes](../validation/gh-msgq-btf-runtime-comparison-20270101.json) continuam correspondendo à candidata sem BTF.

A candidata usa `6.12.23-4k` no primeiro campo de vermagic e o original usa `6.12.23-maybe-dirty-4k`. Na árvore histórica, `kernel/module/version.c` ignora o primeiro campo de `same_magic` quando há CRCs. Isso explica por que a diferença pode ser tolerada nessa implementação. A identidade da implementação com o kernel em execução e a aceitação do módulo continuam sem comprovação. A candidata não foi assinada nem instalada. Um ensaio pode exigir alteração de `vendor_boot` e de sua cadeia de integridade. O procedimento usual de trocar apenas `vendor_dlkm` não está comprovado para este módulo.

**English.** The live build ID matches stock. Three shared layouts match runtime kernel BTF and two split-BTF copies reproduced identically. The historical kernel's `same_magic` skips the release field when CRCs are present, but acceptance by the running kernel remains untested. Inventory places the stock module in `vendor_boot`, so the usual `vendor_dlkm`-only trial is not established. No module was installed.

The general [layout tool](../tools/check_runtime_btf_layouts.py) can compare other selected types. Use Android pahole 1.25 and LLVM objcopy for the recorded encoding, and a new host output directory.

~~~sh
python3 tools/check_runtime_btf_layouts.py \
  --type raw_spinlock --type wait_queue_head --type list_head \
  --btf "$RUNTIME_BTF" --candidate "$LINKED_KO" --encode-out "$NEW_HOST_DIR"
python3 tools/check_live_module_build_id.py \
  --adb "$ADB" --module gh_msgq --stock "$STOCK_KO"
~~~
