# pcie-pdc · Sources / Fontes

[Qualcomm PCIe PDC source](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/soc/qcom/pcie-pdc.c) at `e3790eee85fb8ebee9df53b6fe198980b5a76467`, GPL-2.0-only.

Local file `references/nx809j-pcie-pdc/pcie-pdc.c`.
Git blob `3392b267ac4b3b7dadaad2299438d272a7265a7f`. SHA-256 `aa8c37435d084c4c6fd13603a610b63b8dcd3c217dfc4d615bd007b779036095`.

The candidate adds the platform-device header and removes the public configuration-dependent stub header. It replaces the newer SoC tables with the canoe and alor tables observed in the stock NX809J ELF. Their values were read from the stock module's data symbols. The diagnostic symbol table is filtered to remove the candidate's own export. [Candidate](../../drivers/pcie-pdc/) · [Patch](changes.patch) · [Symbol map](symbol-map.json).

O candidato adiciona o cabeçalho de dispositivo de plataforma e remove o cabeçalho público que oferecia uma implementação vazia dependente de configuração. As tabelas canoe e alor foram recuperadas dos símbolos de dados do módulo original. A tabela de símbolos de diagnóstico é filtrada para excluir a exportação do próprio candidato.

Stock module SHA-256 `8fc3cdcc6ce2c6209e23ab451c4cbf122c31194560597460586b99cae57bbff0`.
