# AW86320 · Revisão parcial / Partial review

## Português

**Diagnóstico offline.** Foram reimplementadas 12 rotinas selecionadas de 37 símbolos de função do ELF original. O objeto não registra um driver e não tem ponto de entrada de módulo. As 12 sequências de bytes ainda diferem das originais. A comparação normalizada do runtime também diverge.

A emulação ARM64 comparou 1.569 cenários com serviços I²C, atrasos e filas simulados. Os campos observados coincidiram nos caminhos de leitura, escrita, máscaras, configuração de registradores, IRQ, reprodução selecionada e temporização. Os 17/17 CRCs importados pela candidata coincidem com os compartilhados pelo original, que importa 46. As mensagens de log foram omitidas. O código rejeita o comprimento máximo inválido para evitar estouro de alocação.

Duas compilações limpas produziram o mesmo objeto. A compilação avisou sobre a ausência de `Module.symvers` no diretório do kernel e sobre a versão diferente do compilador. Os CRCs foram comparados com as versões presentes nos objetos gerados. O BTF não foi gerado por falta de `vmlinux`.

Ainda faltam probe e remoção, integração com o dispositivo, firmware, reprodução completa e ciclo de energia. Não houve assinatura, acesso ao aparelho, instalação ou teste físico.

## English

**Offline diagnostic.** Twelve selected routines were reimplemented from 37 stock function symbols. The object has no driver registration or module entry point. All 12 raw function byte sequences differ from stock, as does the normalized runtime.

ARM64 emulation compared 1,569 scenarios using mocked I2C, delays and workqueues. Observed fields matched for reads, writes, masks, register setup, IRQ, selected playback and timing paths. All 17 candidate import CRCs match the shared stock imports, out of 46 stock imports. Logging is omitted. The candidate rejects the invalid maximum length to avoid allocation overflow.

Two clean builds produced identical objects. The build warned that the kernel output lacks `Module.symvers` and that the compiler version differs. CRCs were compared in the generated objects. BTF was skipped because `vmlinux` was unavailable.

Probe and removal, device integration, firmware, complete playback and power lifecycle remain pending. No signing, phone access, installation or physical testing occurred.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-aw86320-core/SOURCE.md) · [Emulação / Emulation](../validation/aw86320-core-offline-emulation.json) · [CRCs](../validation/aw86320-core-offline-versions.json) · [Funções / Functions](../validation/aw86320-core-offline-functions.json) · [Runtime](../validation/aw86320-core-offline-runtime.json) · [Resumo / Summary](../validation/aw86320-core-trial.json)

## Reprodução / Reproduction

Use [build_aw86320_core_review.sh](../tools/build_aw86320_core_review.sh) with `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` and `TEST_PYTHON` set. The test Python requires pyelftools and Unicorn. Set the Android LLVM toolchain on `PATH`. The output directory must not exist. The script only builds and compares local files.
