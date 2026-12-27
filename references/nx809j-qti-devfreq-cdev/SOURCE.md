# qti_devfreq_cdev · Sources / Fontes

[Qualcomm source in Crisp](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/thermal/qcom/qti_devfreq_cdev.c) at `e3790eee85fb8ebee9df53b6fe198980b5a76467`, GPL-2.0-only.

Local file `references/nx809j-qti-devfreq-cdev/qti_devfreq_cdev.c`.
Git blob `37f32cb2cd413e8cb84592c62839519ebdb1a3fb`. SHA-256 `1a43c1bf6f1b836e7456da58c5f75d3787db9891e403ed6d03ca0e046a76899c`.

The public source uses delayed work. The candidate restores the synchronous device lookup and device link observed in the NX809J module, uses managed allocations and adapts removal to the prepared kernel. The frequency table, QoS requests, error cleanup and registration were compared with the original in emulation. The unused integer at offset 0x28 preserves the observed layout. [Candidate](../../drivers/qti_devfreq_cdev/) · [Patch](changes.patch) · [Symbol map](symbol-map.json).

A fonte pública usa trabalho adiado. O candidato restaura a busca síncrona do dispositivo e o vínculo observados no módulo NX809J, usa alocações gerenciadas e adapta a remoção ao kernel preparado. A tabela de frequências, as solicitações QoS, a limpeza de erros e o registro foram comparados em emulação. O inteiro não usado em 0x28 preserva o layout observado.

Stock module SHA-256 `7d21f75beb2e49774962c33335c6cae85b7cfb9a0cca4aa0acbd9f04025d9b28`. Import CRCs came from the diagnostic symbol table.
