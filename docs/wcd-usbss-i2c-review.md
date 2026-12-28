# wcd_usbss_i2c · Revisão offline / Offline review

## Português

**Candidata parcial compilada.** O driver controla a interface I2C do comutador USB e áudio WCD USBSS. A base pública Qualcomm na árvore OnePlus sm8850 contém os 42/42 nomes de funções do ELF, incluindo entrada e saída. Trinta e uma funções coincidem em bytes brutos. A candidata contém 50 símbolos de função, incluindo auxiliares adicionais.

A comparação ARM64 identificou diferenças na aplicação dos resistores SBU, no tratamento de conformidade USB e no limite de tentativas de retomada de energia. A candidata agora consulta a configuração de conformidade nas sequências observadas e usa oito tentativas. Foram comparados 1.200 casos de I2C, 3.780 consultas de permissões, 2.048 casos de trabalho analógico, 240 de notificadores, 1.280 de alimentação, suspensão e USB e 5.760 transições de comutação. Os testes usam serviços e registradores simulados.

Os 69 CRCs de importação e os 12 de exportação do original coincidem. A candidata importa nove símbolos adicionais. Nome, licença, aliases, dependência e `vermagic` coincidem na configuração local isolada. Duas compilações limpas produziram SHA-256 `fab27fbd9f6ae6dee857d5aab7eea758456958060fb328e28c3f350b007b8248`.

O runtime normalizado ainda difere. A sondagem completa, a remoção, a proteção contra surtos, a concorrência e a integração real precisam de revisão adicional. Os testes de comutação não exercitam a fila adicional de surtos da candidata. O compilador local difere do original e o BTF foi omitido sem `vmlinux`. O provedor de debug foi inferido pela dependência declarada. Nada foi assinado, instalado ou carregado.

## English

**Partial compiled candidate.** The driver controls the WCD USBSS USB and audio switch over I2C. The public Qualcomm base in the OnePlus sm8850 tree contains all 42 stock function names, including module entry and exit. Thirty-one functions match in raw bytes. The candidate contains 50 function symbols, including additional helpers.

ARM64 comparison identified differences in SBU pull-down handling, USB compliance and the runtime power retry limit. The candidate now checks compliance in the observed sequences and uses eight retries. Comparisons covered 1,200 I2C cases, 3,780 register permission checks, 2,048 analog work cases, 240 notifier cases, 1,280 power, sleep and USB cases and 5,760 switching transitions. Tests use simulated services and registers.

All 69 stock import CRCs and 12 export CRCs match. The candidate imports nine additional symbols. Name, license, aliases, dependency and `vermagic` match in the isolated local configuration. Two clean builds produced SHA-256 `fab27fbd9f6ae6dee857d5aab7eea758456958060fb328e28c3f350b007b8248`.

Normalized runtime still differs. Full probe, removal, surge protection, concurrency and real integration need further review. Switching tests do not exercise the candidate's additional surge workqueue. The local compiler differs from stock and BTF was skipped without `vmlinux`. Debug provider ownership is inferred from the declared dependency. Nothing was signed, installed or loaded.

## Evidências / Evidence

[Fontes / Sources](../references/oneplus-sm8850-wcd-usbss/SOURCE.md) · [Código / Code](../drivers/wcd-usbss-i2c/) · [I2C](../validation/wcd-usbss-i2c-offline-emulation.json) · [Sequências / Sequences](../validation/wcd-usbss-i2c-offline-sequences.json) · [Comutação / Switching](../validation/wcd-usbss-i2c-offline-switch.json) · [CRCs](../validation/wcd-usbss-i2c-offline-versions.json) · [Funções / Functions](../validation/wcd-usbss-i2c-offline-functions.json) · [Metadados / Metadata](../validation/wcd-usbss-i2c-offline-metadata.json) · [Runtime](../validation/wcd-usbss-i2c-offline-runtime.json) · [Resumo / Summary](../validation/wcd-usbss-i2c-trial.json)

## Reprodução / Reproduction

Execute [build_wcd_usbss_i2c_review.sh](../tools/build_wcd_usbss_i2c_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e opcionalmente `TEST_PYTHON` definidos. LLVM Android deve estar no `PATH`. O Python requer pyelftools e Unicorn. O diretório de saída deve ser novo. / The script only builds and compares local files.
