# PM8941 power key — source record / registro de fontes

## Base used / Base utilizada

- [Pinned Nubia common source](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/input/misc/pm8941-pwrkey.c)
- Revision / revisão `efee6f411184886b0fbdaf63fc9db36b3ed96036`
- License / licença `GPL-2.0-only`
- Local copy / cópia local [pm8941-pwrkey-common.c](pm8941-pwrkey-common.c)
- Git blob `bab710023d8f1c2bbd04ca02d1571fddafc89006`
- SHA-256 `a6294dcb20e933aa7d8f2a878283111e5ac9b592575e393455d4ed624655df20`

The local original and pinned GitHub blob agree. The [candidate](../../drivers/pm8941_pwrkey/) adapts the common source using the locally available stock module and behavioral references. O original local coincide com o arquivo da revisão fixada. A candidata adapta essa base com base no módulo original e nas referências de comportamento.

## Reviewed / Consultadas

- [OnePlus SM8650 source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8650/blob/e39bf7032e38c547d588372a11a5dd55eb714860/drivers/input/misc/pm8941-pwrkey.c), revision `e39bf7032e38c547d588372a11a5dd55eb714860`, GPL-2.0-only, Git blob `4b513b1a9709872a53b4d072c186f0417bb9bd71`, SHA-256 `e1083f2e9de05f17d3c9b7031b590ecccf2295faf96a6750ab0e97efbc06f151`. Reviewed for hardware initialization and power management. Local research copy `.build/pm8941-research/oneplus.c`.
- [Behavioral references](decompiled-references.json) from the pinned Nubia repository, with individual URLs, Git blob IDs and SHA-256 hashes. The decompiled files were reviewed only. Their license was not established and they are not redistributed here. As cópias de análise ficam em `.build/pm8941-research/decompiled/`.
- [Linux v6.12 power-key driver](https://github.com/torvalds/linux/blob/v6.12/drivers/input/misc/pm8941-pwrkey.c), GPL-2.0-only, and [managed resource documentation](https://github.com/torvalds/linux/blob/v6.12/Documentation/driver-api/driver-model/devres.rst). Reviewed for common behavior and resource lifetime.
- [Linux device-tree binding](https://linux.googlesource.com/linux/kernel/git/tip/tip/%2B/refs/heads/perf/urgent/Documentation/devicetree/bindings/input/qcom%2Cpm8941-pwrkey.yaml) was reviewed for device-tree properties. The branch is moving and the document was not copied.

## Stock evidence / Evidência original

The stock `pm8941-pwrkey.ko` used for emulation has SHA-256 `4d7ef3fecc9d925adbdc0065d37bdea655d24fcab4ebef3d1dad41d28c20e8b6`. It was read from the existing local module collection. No phone was accessed during this reconstruction. Os CRCs foram obtidos da tabela diagnóstica local usada no build.

## Timer behavior reviewed / Comportamento do temporizador consultado

- [Linux v6.12 timer implementation](https://github.com/torvalds/linux/blob/v6.12/kernel/time/timer.c), tag `v6.12`, SPDX `GPL-2.0`, Git blob `0fc9d066a7be46a18617b728ca8e0116a51f030e`, SHA-256 `04d3df1d76d244c33714f73176b1f60b055b50fe56e836567af77e889cc1cf5d`. Reviewed only, downloaded to `/tmp/nx-linux-v612-timer.c`. The local build tree also contains `kernel/time/timer.c` with SHA-256 `710b25c230bd217ee4d0c35f57b0b8c50fceba395f3e0a9b8144f98deb42ffd8`.
- The stock module was reviewed with Ghidra 12.2 via REA. [Review](../../validation/pm8941-pwrkey-ghidra-review.json) records the selected functions and findings. O teste emulado verifica a diferença na entrada de `mod_timer`.

## Additional source review / Revisão adicional

[OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/input/misc/pm8941-pwrkey.c), revision `d56830f69fa7cdda22716d65c8a7c89848938cf2`, SHA-256 `eece2cea2125d84ccbe02453243abfceaf8ab783d8c55998dd8f87c69ec18520`, GPL-2.0-only. Reviewed only. A tentativa com a fonte comum está [registrada](../../validation/pm8941-pwrkey-common-strict-attempt.json).
