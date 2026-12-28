# wcd_usbss_i2c · Revisão offline / Offline review

## Português

**Candidata parcial compilada.** O driver controla a interface I2C do comutador USB e áudio WCD USBSS. A base pública Qualcomm na árvore OnePlus sm8850 contém os 42/42 nomes de funções do ELF, incluindo entrada e saída do módulo. Vinte e oito funções coincidem em bytes brutos. A base tem alterações específicas do OnePlus e permanece em revisão.

Foram comparados 1.200 cenários de I2C e paginação, 3.780 consultas de permissões dos registradores, 2.048 casos de trabalho analógico e 240 casos de registro e remoção de notificadores. Os resultados observados coincidiram com serviços, memória e I2C simulados. A função auxiliar de notificação foi adaptada após a emulação identificar uma diferença para modos USB adicionais.

Os 69 CRCs de importação do original e os 12 CRCs de exportação coincidem. A candidata importa nove símbolos adicionais. Nome, licença, aliases e dependência declarada coincidem após atribuição inferida do provedor de debug. O `vermagic` e o runtime normalizado diferem. Duas compilações limpas produziram SHA-256 `d7e5eeb9e1e07febfed127b45835156ac93a1abaa250b382547e6c42fbb0c024`.

A sondagem completa, a sequência de comutação, SDAM, energia, proteção contra surtos, suspensão e concorrência ainda precisam de comparação detalhada. Os registradores reais e o dispositivo não foram testados. O compilador difere do usado no kernel local e o BTF foi omitido sem `vmlinux`. Nada foi assinado, instalado ou carregado.

## English

**Partial compiled candidate.** This driver controls the WCD USBSS USB and audio switch over I2C. The public Qualcomm base in the OnePlus sm8850 tree contains all 42 stock function names, including module entry and exit. Twenty-eight functions match in raw bytes. OnePlus-specific changes remain under review.

Comparisons matched in 1,200 I2C and page cases, 3,780 register permission checks, 2,048 analog work cases and 240 notifier registration and removal cases with simulated services, memory and I2C. The notification helper was adapted after emulation exposed a difference for additional USB modes.

All 69 stock import CRCs and 12 export CRCs match. The candidate imports nine additional symbols. Name, license, aliases and declared dependency match after inferred debug provider attribution. `vermagic` and normalized runtime differ. Two clean builds produced SHA-256 `d7e5eeb9e1e07febfed127b45835156ac93a1abaa250b382547e6c42fbb0c024`.

Full probe, switching sequences, SDAM, power, surge protection, suspend and concurrency need further comparison. Real registers and hardware remain untested. The compiler differs from the local kernel compiler and BTF was skipped without `vmlinux`. Nothing was signed, installed or loaded.

## Evidências / Evidence

[Fontes / Sources](../references/oneplus-sm8850-wcd-usbss/SOURCE.md) · [Código / Code](../drivers/wcd-usbss-i2c/) · [Emulação / Emulation](../validation/wcd-usbss-i2c-offline-emulation.json) · [CRCs](../validation/wcd-usbss-i2c-offline-versions.json) · [Funções / Functions](../validation/wcd-usbss-i2c-offline-functions.json) · [Metadados / Metadata](../validation/wcd-usbss-i2c-offline-metadata.json) · [Runtime](../validation/wcd-usbss-i2c-offline-runtime.json) · [Resumo / Summary](../validation/wcd-usbss-i2c-trial.json)

## Reprodução / Reproduction

Execute [build_wcd_usbss_i2c_review.sh](../tools/build_wcd_usbss_i2c_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e opcionalmente `TEST_PYTHON` definidos. LLVM Android deve estar no `PATH`. O Python requer pyelftools e Unicorn. O diretório de saída deve ser novo. / The script only builds and compares local files.
