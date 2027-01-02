# gh_arm_drv · revisão e preparação / review and preparation

## Português

As [fontes fixadas](../references/nx809j-boot-candidates/gh_arm_drv.json) e o [registro de origem](../references/nx809j-gh-arm-drv-source-abi/sources.json) identificam os arquivos usados. Duas compilações independentes com caminhos normalizados produziram o mesmo ELF. Coincidiram 7/7 funções em bytes, 10/10 CRCs de importação, 5/5 de exportação e 7/7 prefixos KCFI. O runtime normalizado incluiu dados nomeados, BSS e etiquetas de alocação. O original não expôs identificadores de tipo KCFI comparáveis.

A [simulação ARM64](../validation/gh-arm-drv-arm64-emulation-20270102.json) comparou 90 casos de tradução, alocação e liberação de IRQ, validação de saída de VM e inicialização. Os serviços IRQ e IDR foram simulados. O hipervisor e a suspensão não foram testados.

A cópia foi assinada localmente com o [certificado público](../certificates/coding-br-gh-arm-drv-trial.pem). O [par AVB](../validation/gh-arm-drv-boot-trial-20270102.json) passou nas verificações locais e preservou os três módulos de memória e `gh_msgq`. A [linha de base](../validation/gh-arm-drv-device-baseline-20270102.json) confirmou o original ativo e o vínculo com `gh_rm_drv`. O [ensaio autorizado](gh-arm-drv-device-trial.md) confirmou boot, identidade e vínculo após a verificação da recuperação.

## English

Two clean path-normalized builds produced the same ELF. All seven function bodies, ten import CRCs, five export CRCs and seven identifiable KCFI prefixes matched. Normalized runtime included named data, BSS and allocation tags. Stock KCFI type IDs were unavailable.

The [ARM64 simulation](../validation/gh-arm-drv-arm64-emulation-20270102.json) matched in 90 cases using simulated IRQ and IDR services. The hypervisor and suspend remain untested.

A copy was signed locally. The AVB pair passed local checks and preserved the three memory modules and `gh_msgq`. The read-only baseline confirmed stock identity and binding to `gh_rm_drv`. The [authorized trial](gh-arm-drv-device-trial.md) confirmed boot, identity and binding after TWRP recovery verification.

## Evidências / Evidence

- [Reprodutibilidade / Reproducibility](../validation/gh-arm-drv-reproducibility-20270102.json)
- [Assinatura / Signature](../validation/gh-arm-drv-signed-trial-20270102.json)
- [Preparação](../tools/prepare_gh_arm_drv_boot_trial.py) · [TWRP](../tools/gh_arm_drv_boot_trial.sh) · [Sonda / Probe](../tools/probe_gh_arm_drv_boot_trial.py)

## Reprodução / Reproduction

Use o ambiente descrito em [gh_msgq](gh-msgq-offline-review.md). / Use the prepared ARM64 environment.

~~~sh
export BOOT_MANIFEST="$PWD/references/nx809j-gh-arm-repro/boot-stock-manifest.json"
export NORMALIZE_BUILD_PATHS=1
OUT="$BUILD_A" bash tools/build_boot_candidate.sh gh_arm_drv
OUT="$BUILD_B" bash tools/build_boot_candidate.sh gh_arm_drv
python3 tools/check_gh_arm_drv_reproducibility.py \
  --first "$BUILD_A" --second "$BUILD_B" --stock "$VENDOR_BOOT/gh_arm_drv.ko"
~~~
