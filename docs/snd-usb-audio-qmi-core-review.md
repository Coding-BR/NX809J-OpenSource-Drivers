# snd-usb-audio-qmi · Revisão offline / Offline review

## Português

**Candidata parcial de diagnóstico.** Há 17/22 funções nomeadas com o mesmo nome na candidata. A inicialização e a liberação da plataforma e a sondagem foram modeladas em auxiliares de revisão. Esses auxiliares recebem tabelas e ponteiros do chamador. O objeto não possui pontos de entrada e saída do módulo nem registra um driver. Permanecem pendentes o processamento completo de `handle_uaudio_stream_req`, `prepare_qmi_response` e a integração das tabelas e dos pontos de entrada.

A comparação ARM64 passou em 12.759 cenários de funções auxiliares e 20 cenários de ciclo de vida da plataforma, com serviços simulados. Os novos testes cobrem alocação, propriedades, domínio IOMMU, registro, liberação e falhas. Um teste adicional exclusivo da candidata verifica a liberação sem serviço criado. Outros cinco casos verificam apenas a rejeição de índices inválidos pela candidata. Os três descritores QMI coincidem recursivamente em tipo, tamanho, deslocamento e estrutura.

Os 50/50 CRCs de importação da candidata coincidem com o original, que possui 67 importações. Apenas 2/22 funções originais coincidem em bytes. O runtime normalizado diverge. Duas compilações limpas produziram objetos idênticos.

A simulação não reproduz hardware USB, DSP, IOMMU, concorrência ou transporte QMI real. Parte dos logs foi omitida e entradas inválidas de certos caminhos são rejeitadas antes de indexar estruturas. A compilação avisou sobre `Module.symvers` ausente na saída do kernel e versão diferente do compilador. O BTF foi omitido sem `vmlinux`. Nenhum módulo foi assinado ou instalado e o smartphone não foi acessado.

## English

**Partial diagnostic candidate.** Seventeen of 22 named functions have same-name counterparts. Platform registration, cleanup and probe are modeled in review helpers. The helpers receive tables and pointers from their caller. The object has no module entry or exit points and does not register a driver. Full `handle_uaudio_stream_req` and `prepare_qmi_response` processing, and integration of the tables and entry points, remain pending.

ARM64 comparison passed 12,759 helper scenarios and 20 platform lifecycle scenarios with mocked services. The new tests cover allocation, properties, IOMMU domain, registration, release and failures. One additional candidate-only test checks cleanup without a created service. Five other cases check candidate-only rejection of invalid indices. All three QMI descriptors match recursively in type, size, offset and structure.

All 50 candidate import CRCs match stock, which has 67 imports. Only 2/22 stock functions match in raw bytes. Normalized runtime differs. Two clean builds produced identical objects.

Simulation does not validate real USB, DSP, IOMMU, concurrency or QMI transport. Some logging is omitted and certain invalid inputs are rejected before indexing. The build warned about missing kernel-output `Module.symvers` and a different compiler version. BTF was skipped without `vmlinux`. No module was signed or installed and the phone was not accessed.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-snd-usb-audio-qmi-core/SOURCE.md) · [Emulação / Emulation](../validation/snd-usb-audio-qmi-core-offline-emulation.json) · [Ciclo de vida / Lifecycle](../validation/snd-usb-audio-qmi-core-offline-probe.json) · [Descritores / Descriptors](../validation/snd-usb-audio-qmi-core-offline-descriptors.json) · [CRCs](../validation/snd-usb-audio-qmi-core-offline-versions.json) · [Funções / Functions](../validation/snd-usb-audio-qmi-core-offline-functions.json) · [Runtime](../validation/snd-usb-audio-qmi-core-offline-runtime.json) · [Resumo / Summary](../validation/snd-usb-audio-qmi-core-trial.json)

## Reprodução / Reproduction

Execute [build_snd_usb_audio_qmi_core_review.sh](../tools/build_snd_usb_audio_qmi_core_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e `TEST_PYTHON` definidos. O compilador Android LLVM deve estar no `PATH`. O Python de teste requer pyelftools e Unicorn. O diretório de saída deve ser novo. / The script builds and compares local files only.

## Atualização contínua / Ongoing updates

Ao encontrar uma nova fonte, registre o endereço, versão ou commit, licença, hash e arquivo local. Indique se foi usada ou apenas consultada. Ao validar um driver, atualize este registro, o README, o painel e o relatório do driver com os resultados, limites e evidências. Preserve o estado pendente de funções ainda não testadas.

When a new source is found, record its URL, revision, license, hash and local file. Mark whether it was used or reviewed. After a driver passes validation, update the log, README, dashboard and driver report with results, limitations and evidence. Keep untested functions marked pending.
