# AW86320 · Reconstrução offline / Offline reconstruction

## Português

**Candidata parcial, sem instalação.** O código agora inclui registro I²C, sondagem, controles proc, reprodução, temporização, firmware, energia e remoção. A compilação local contém ponto de entrada e saída do módulo. A equivalência integral permanece pendente.

A comparação ARM64 passou em 2.084 cenários com serviços simulados. Outros seis casos verificam apenas os limites da candidata para firmware inválido. Os testes cobrem transações I²C, configuração, IRQ, caminhos de reprodução, leitura e escrita dos controles, firmware e RAM, sondagem, registro e remoção. As chamadas de serviço e os campos observados coincidiram nos casos comparados.

Os 44/44 CRCs importados pela candidata coincidem com os do original, que possui 46 importações. As duas importações ausentes correspondem aos logs omitidos. As 23/23 etiquetas KCFI verificadas coincidem. Há 36 símbolos de função com nome correspondente entre os 37 do original. A cópia interna de usuário foi substituída por um auxiliar que usa a API do kernel. Apenas 4/37 funções coincidem em bytes e o runtime normalizado diverge.

Três compilações limpas produziram o mesmo objeto. A compilação avisou sobre a ausência de `Module.symvers` no diretório do kernel e a versão diferente do compilador. O BTF foi omitido por falta de `vmlinux`. Os CRCs foram comparados nos objetos gerados.

A candidata rejeita firmware malformado ou maior que o buffer de leitura antes de acessar o dispositivo. O original pode disparar uma exceção em certos tamanhos. Logs foram omitidos. Firmware real, GPIO, concorrência, integração com o kernel do aparelho e comportamento físico continuam sem teste. Nenhum módulo foi assinado ou instalado. Não houve acesso ao smartphone nesta revisão.

## English

**Partial candidate, no installation.** The code includes I2C registration, probe, proc controls, playback, timing, firmware, power and removal. The local build has module entry and exit points. Full equivalence remains pending.

ARM64 comparison passed 2,084 scenarios with mocked services. Six additional cases check malformed firmware bounds on the candidate alone. Tests cover I2C, setup, IRQ, playback paths, controls, firmware and RAM, probe, registration and removal. Observed fields and service calls matched in the compared cases.

All 44 candidate import CRCs match stock, which has 46 imports. The two omitted imports are logging functions. All 23 checked KCFI tags match. Thirty-six of 37 stock function symbols have same-name counterparts. A local helper using the kernel API replaces the internal user-copy function. Only 4/37 functions match in raw bytes, and normalized runtime differs.

Three clean builds produced identical objects. The build warned about missing kernel-output `Module.symvers` and a different compiler version. BTF was skipped without `vmlinux`. CRCs were compared in the generated objects.

The candidate rejects malformed firmware or lengths exceeding the read buffer before device access. Stock can trap on certain sizes. Logging is omitted. Real firmware, GPIO, concurrency, target-kernel integration and physical behavior remain untested. No module was signed or installed. This review did not access the phone.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-aw86320-core/SOURCE.md) · [Emulação / Emulation](../validation/aw86320-core-offline-emulation.json) · [CRCs](../validation/aw86320-core-offline-versions.json) · [KCFI](../validation/aw86320-core-offline-kcfi.json) · [Funções / Functions](../validation/aw86320-core-offline-functions.json) · [Runtime](../validation/aw86320-core-offline-runtime.json) · [Resumo / Summary](../validation/aw86320-core-trial.json)

## Reprodução / Reproduction

Use [build_aw86320_core_review.sh](../tools/build_aw86320_core_review.sh) with `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` and `TEST_PYTHON` set. The test Python requires pyelftools and Unicorn. Set the Android LLVM toolchain on `PATH`. The output directory must not exist. The script only builds and compares local files.


## 2026-12-30 · Nome do módulo e preparação / Module name and preparation

O Kbuild agora produz `aw86320.ko`, com nome e licença do original. Duas compilações idênticas passaram nos 2.084 casos simulados, 44/44 CRCs compartilhados e 23/23 etiquetas KCFI. O runtime e o `vermagic` diferem. A assinatura e as imagens foram verificadas localmente. Nenhuma partição foi gravada.

A leitura do firmware instalado conferiu os limites e o checksum usados pela candidata. O [estado do aparelho](../validation/aw86320-device-baseline.json) mostrou o módulo original ativo e o driver registrado, sem dispositivo I2C vinculado visível. A identidade do dispositivo `haptic_hv` não foi atribuída ao AW86320. Não foi realizado teste de vibração.

Kbuild now produces the stock module name and license. Two identical builds passed the simulated cases and shared CRC/KCFI checks. Runtime and vermagic differ. Signature and images passed local preflight. The installed firmware passed a read-only layout and checksum check. The original module is live and its driver registered, with no bound I2C device visible. Physical vibration remains untested.

[Assinatura / Signature](../validation/aw86320-signed-trial.json) · [Imagens / Images](../validation/aw86320-image-preflight.json) · [Firmware](../validation/aw86320-device-firmware-layout.json) · [Estado / State](../validation/aw86320-device-baseline.json) · [Versões](../validation/aw86320-repro-versions.json) · [KCFI](../validation/aw86320-repro-kcfi.json)
