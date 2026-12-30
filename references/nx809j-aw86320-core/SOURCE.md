# AW86320 · Fontes e análise / Sources and analysis

## Material utilizado / Material used

- ELF original coletado do NX809J / Stock NX809J ELF
  - Caminho local / Local path `../nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/aw86320.ko` (relative to repository root).
  - SHA-256 `0ea02c77294f3cc5eeafb1ae1c47cd4e6e1d9f3491662f17ed26d3da2224fddc`.
  - Metadado de licença do módulo / Module license metadata `GPL v2`. The original is preserved locally and is not distributed here.
  - A desmontagem ARM64 e a análise Ghidra orientaram o código diagnóstico em [drivers/aw86320-core](../../drivers/aw86320-core/). / ARM64 disassembly and Ghidra analysis guided the diagnostic code.
- REA/Ghidra 12.2, análise de arquivo imutável / immutable-file analysis, evidence ID `ev_0c310779f1f6ce10faf6c56a1a3c926c7e5ac02e2aebc915dd7d91f1ca68dcbe`. A análise incluiu 13 rotinas de I²C, configuração, reprodução, temporização e IRQ. / Analysis covered 13 I2C, setup, playback, timing and IRQ routines. Pseudocódigo é uma interpretação do binário. / Pseudocode is an interpretation of the binary.
- Código local / Local source [aw86320_core_review.c](../../drivers/aw86320-core/aw86320_core_review.c), GPL-2.0-only, SHA-256 `fc853185ffc7f2f658741e493a5364eee230e3eff327f68834891d4099143416`. Revisão local construída nesta alteração / local revision in this change.

## Referências consultadas / References reviewed

- [Awinic AW86320CSR](https://www.awinic.com/en/productDetail/AW86320CSR) descreve a interface I²C e o componente. / Describes the I2C interface and component.
- [Awinic AW86320_Driver_Qcom](https://www.awinic.com/en/driver/AW86320CSR/597) lista `AW86320_Drvier_QCOM_V0.1.2`. A página não comprovou uma licença de redistribuição do código. Nenhum arquivo desse pacote foi usado. / The page lists a Qualcomm driver. Redistribution licensing was not established and no files from the package were used.
- Pesquisas públicas por nomes de funções e repositórios não localizaram código correspondente com licença confirmada. / Public searches for function names and repositories did not locate a matching source with a confirmed license.

[Resultados / Results](../../docs/aw86320-core-review.md)

## Análise adicional / Additional analysis

REA/Ghidra examinou controles, firmware, ciclo de vida, sondagem e registro. / REA/Ghidra examined controls, firmware, lifecycle, probe and registration.

- Controles / Controls `ev_f5dbf0d161f0579466ee7bd98ef209e9ef4b14a4b0141249fda5928179961a6b`
- Ciclo de vida e firmware / Lifecycle and firmware `ev_b81671facf4e8f257b22e6b1a49767bfa795e5e9e512de26f956b9ea2c215662`
- Sondagem e registro / Probe and registration `ev_d162de6b1ddcdfa357541c1b4fc7c7a44c6cf016884325d19fa6e1bc4563eaaa`

O código local agora inclui o registro do módulo, a tabela I²C, operações de energia, controles proc e análise de firmware. As funções de cópia usam a API do kernel. Limites de tamanho foram acrescentados ao processamento de firmware. / The local candidate now includes module registration, the I2C table, power operations, proc controls and firmware parsing. Copy operations use the kernel API. Firmware size checks were added.


A compilação atual usa o nome de módulo `aw86320` e a licença `GPL v2`. A descrição identifica a reconstrução Coding-BR. A [verificação de firmware](../../validation/aw86320-device-firmware-layout.json) leu apenas o arquivo instalado e registrou hash, tamanho e limites. Os bytes do firmware não foram publicados. / The current build uses the stock module name and license. The installed firmware was checked read-only for layout and checksum; its bytes are not published.
