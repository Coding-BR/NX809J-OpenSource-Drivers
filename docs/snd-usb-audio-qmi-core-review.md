# snd-usb-audio-qmi · Revisão offline / Offline review

## Português

**Candidata parcial de diagnóstico.** Foram reconstruídas 17 das 22 funções nomeadas do ELF. O objeto não registra um driver nem contém pontos de entrada e saída do módulo. Permanecem pendentes `uaudio_qmi_plat_probe`, `handle_uaudio_stream_req`, `prepare_qmi_response`, `init_module` e `cleanup_module`.

A comparação ARM64 passou em 12.759 cenários com serviços simulados. Outros cinco casos verificam apenas a rejeição de índices inválidos pela candidata. Os testes cobrem formatos, intervalos, alocação de IOVA, mapeamento e desmapeamento IOMMU, abertura e fechamento de fluxos, limpeza, desconexão e callbacks QMI. Os três descritores QMI coincidem recursivamente em tipo, tamanho, deslocamento e estrutura.

Os 37/37 CRCs de importação da candidata coincidem com o original, que possui 67 importações. Apenas 2/22 funções originais coincidem em bytes. O runtime normalizado diverge. Duas compilações limpas produziram objetos idênticos.

A simulação não reproduz hardware USB, DSP, IOMMU, concorrência ou transporte QMI real. Logs foram omitidos e entradas inválidas de certos caminhos são rejeitadas antes de indexar estruturas. A compilação avisou sobre `Module.symvers` ausente na saída do kernel e versão diferente do compilador. O BTF foi omitido sem `vmlinux`. Nenhum módulo foi assinado ou instalado e o smartphone não foi acessado.

## English

**Partial diagnostic candidate.** Seventeen of the 22 named ELF functions have counterparts. The object has no module entry or exit points and does not register a driver. `uaudio_qmi_plat_probe`, `handle_uaudio_stream_req`, `prepare_qmi_response`, `init_module` and `cleanup_module` remain pending.

ARM64 comparison passed 12,759 scenarios with mocked services. Five additional cases check candidate-only rejection of invalid indices. Coverage includes formats, intervals, IOVA allocation, IOMMU mapping and unmapping, stream enable and disable, cleanup, disconnect and QMI callbacks. All three QMI descriptors match recursively in type, size, offset and structure.

All 37 candidate import CRCs match stock, which has 67 imports. Only 2/22 stock functions match in raw bytes. Normalized runtime differs. Two clean builds produced identical objects.

Simulation does not validate real USB, DSP, IOMMU, concurrency or QMI transport. Logging is omitted and certain invalid indices are rejected before access. The build warned about missing kernel-output `Module.symvers` and a different compiler version. BTF was skipped without `vmlinux`. No module was signed or installed and the phone was not accessed.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-snd-usb-audio-qmi-core/SOURCE.md) · [Emulação / Emulation](../validation/snd-usb-audio-qmi-core-offline-emulation.json) · [Descritores / Descriptors](../validation/snd-usb-audio-qmi-core-offline-descriptors.json) · [CRCs](../validation/snd-usb-audio-qmi-core-offline-versions.json) · [Funções / Functions](../validation/snd-usb-audio-qmi-core-offline-functions.json) · [Runtime](../validation/snd-usb-audio-qmi-core-offline-runtime.json) · [Resumo / Summary](../validation/snd-usb-audio-qmi-core-trial.json)

## Reprodução / Reproduction

Execute [build_snd_usb_audio_qmi_core_review.sh](../tools/build_snd_usb_audio_qmi_core_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e `TEST_PYTHON` definidos. O compilador Android LLVM deve estar no `PATH`. O Python de teste requer pyelftools e Unicorn. O diretório de saída deve ser novo. / The script builds and compares local files only.
