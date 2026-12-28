# AW86320 · Fontes e análise / Sources and analysis

## Material utilizado / Material used

- ELF original coletado do NX809J / Stock NX809J ELF
  - Caminho local / Local path `../nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/aw86320.ko` (relative to repository root).
  - SHA-256 `0ea02c77294f3cc5eeafb1ae1c47cd4e6e1d9f3491662f17ed26d3da2224fddc`.
  - Metadado de licença do módulo / Module license metadata `GPL v2`. The original is preserved locally and is not distributed here.
  - A desmontagem ARM64 e a análise Ghidra orientaram o código diagnóstico em [drivers/aw86320-core](../../drivers/aw86320-core/). / ARM64 disassembly and Ghidra analysis guided the diagnostic code.
- REA/Ghidra 12.2, análise de arquivo imutável / immutable-file analysis, evidence ID `ev_0c310779f1f6ce10faf6c56a1a3c926c7e5ac02e2aebc915dd7d91f1ca68dcbe`. A análise incluiu 13 rotinas de I²C, configuração, reprodução, temporização e IRQ. / Analysis covered 13 I2C, setup, playback, timing and IRQ routines. Pseudocódigo é uma interpretação do binário. / Pseudocode is an interpretation of the binary.
- Código local / Local source [aw86320_core_review.c](../../drivers/aw86320-core/aw86320_core_review.c), GPL-2.0-only, SHA-256 `2a38fa7ae33e9fb79fd8f801061398b46b90aec985616615c0709a933721d8f0`. Revisão local construída nesta alteração / local revision in this change.

## Referências consultadas / References reviewed

- [Awinic AW86320CSR](https://www.awinic.com/en/productDetail/AW86320CSR) descreve a interface I²C e o componente. / Describes the I2C interface and component.
- [Awinic AW86320_Driver_Qcom](https://www.awinic.com/en/driver/AW86320CSR/597) lista `AW86320_Drvier_QCOM_V0.1.2`. A página não comprovou uma licença de redistribuição do código. Nenhum arquivo desse pacote foi usado. / The page lists a Qualcomm driver. Redistribution licensing was not established and no files from the package were used.
- Pesquisas públicas por nomes de funções e repositórios não localizaram código correspondente com licença confirmada. / Public searches for function names and repositories did not locate a matching source with a confirmed license.

[Resultados / Results](../../docs/aw86320-core-review.md)
