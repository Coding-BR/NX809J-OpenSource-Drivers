# wcd_usbss_i2c · Revisão offline / Offline review

## Português

**Candidata parcial compilada.** O driver controla a interface I2C do comutador USB e áudio WCD USBSS. A base pública Qualcomm na árvore OnePlus sm8850 contém os 42/42 nomes de funções do ELF. Trinta e duas funções coincidem em bytes brutos.

A comparação ARM64 identificou diferenças na aplicação dos resistores SBU, na conformidade USB, nas tentativas de retomada de energia e na inicialização. A candidata passou a consultar a configuração SBU, usar oito tentativas e aplicar a sequência OVP observada no original. Foram removidos o controle por argumentos de boot e a fila adicional de surtos específicos da base OnePlus.

Passaram 16.320 casos simulados. A cobertura inclui 1.200 casos de I2C, 3.780 consultas de permissões, 2.048 casos de trabalho analógico, 240 de notificadores, 1.280 de alimentação e USB, 5.760 transições de comutação, 12 sequências de inicialização, 720 casos de IRQ SDAM e 1.280 de uma iteração da thread de surtos.

Os 69 CRCs de importação e os 12 de exportação coincidem, sem importações adicionais. Nome, licença, aliases, dependência e `vermagic` coincidem na configuração local isolada. Duas compilações limpas produziram SHA-256 `70b1041b5a877a57b91d650ad5b52534c16a8a19022508c98ef818fafc35f09f`.

O runtime normalizado ainda difere. O teste de sondagem termina antes do registro SDAM. A integração completa, a concorrência e o hardware permanecem sem validação. O compilador local difere do original e o BTF foi omitido sem `vmlinux`. O provedor de debug foi inferido pela dependência declarada. Nada foi assinado, instalado ou carregado.

## English

**Partial compiled candidate.** The driver controls the WCD USBSS USB and audio switch over I2C. The public Qualcomm base in the OnePlus sm8850 tree contains all 42 stock function names. Thirty-two functions match in raw bytes.

ARM64 comparison identified differences in SBU pull-down handling, USB compliance, runtime power retries and initialization. The candidate now checks SBU configuration, uses eight retries and applies the stock OVP sequence. The OnePlus boot-argument policy and additional surge workqueue were removed.

All 16,320 simulated cases passed. Coverage includes 1,200 I2C cases, 3,780 register permission checks, 2,048 analog work cases, 240 notifier cases, 1,280 power and USB cases, 5,760 switching transitions, 12 initialization sequences, 720 SDAM IRQ cases and 1,280 cases of one surge-thread iteration.

All 69 stock import CRCs and 12 export CRCs match with no additional imports. Name, license, aliases, dependency and `vermagic` match in the isolated local configuration. Two clean builds produced SHA-256 `70b1041b5a877a57b91d650ad5b52534c16a8a19022508c98ef818fafc35f09f`.

Normalized runtime still differs. The probe test stops before SDAM registration. Full integration, concurrency and hardware remain unverified. The local compiler differs from stock and BTF was skipped without `vmlinux`. Debug provider ownership is inferred from the declared dependency. Nothing was signed, installed or loaded.

## Evidências / Evidence

[Fontes / Sources](../references/oneplus-sm8850-wcd-usbss/SOURCE.md) · [Código / Code](../drivers/wcd-usbss-i2c/) · [I2C](../validation/wcd-usbss-i2c-offline-emulation.json) · [Sequências / Sequences](../validation/wcd-usbss-i2c-offline-sequences.json) · [Comutação / Switching](../validation/wcd-usbss-i2c-offline-switch.json) · [Inicialização / Probe](../validation/wcd-usbss-i2c-offline-probe-prefix.json) · [SDAM](../validation/wcd-usbss-i2c-offline-sdam.json) · [Surtos / Surge](../validation/wcd-usbss-i2c-offline-surge.json) · [CRCs](../validation/wcd-usbss-i2c-offline-versions.json) · [Funções / Functions](../validation/wcd-usbss-i2c-offline-functions.json) · [Metadados / Metadata](../validation/wcd-usbss-i2c-offline-metadata.json) · [Runtime](../validation/wcd-usbss-i2c-offline-runtime.json) · [Resumo / Summary](../validation/wcd-usbss-i2c-trial.json)

## Reprodução / Reproduction

Execute [build_wcd_usbss_i2c_review.sh](../tools/build_wcd_usbss_i2c_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e opcionalmente `TEST_PYTHON` definidos. LLVM Android deve estar no `PATH`. O Python requer pyelftools e Unicorn. O diretório de saída deve ser novo. / The script only builds and compares local files.

## 2026-12-30 · Preparação ampliada / Expanded preparation

A [revisão do ciclo de vida](wcd-usbss-i2c-device-trial.md) acrescentou limpeza na falha de sondagem e 132 casos simulados. Duas compilações idênticas passaram nos 69 CRCs originais, 12 exportações e 31 prefixos KCFI compartilhados. A candidata acrescenta uma importação. Foram preparadas assinatura e imagens locais. O original continua ativo no aparelho, vinculado a `3-000e`. A instalação exige autorização específica. / The candidate is signed locally, with device installation pending. The simulated first-probe failure path differs intentionally. Physical USB and audio behavior remain unverified.

[Resultados / Results](../validation/wcd-usbss-i2c-next-probe-lifecycle.json) · [Ensaio / Trial](wcd-usbss-i2c-device-trial.md)

## Ensaio posterior / Subsequent device trial

O [ensaio no aparelho](wcd-usbss-i2c-device-trial.md) confirmou boot, identidade e vínculo da candidata. A leitura registrou ADB USB e alimentação online. O usuário confirmou áudio e carga. A troca de papéis permanece sem validação física. / The candidate booted and bound successfully. The user confirmed audio and charging.

## Fontes alternativas revisadas / Alternative sources reviewed

Duas versões públicas adicionais foram compiladas em ARM64. A OnePlus SM8850 apresentou nove importações adicionais e a LineageOS SM8750 não incluiu 16 importações do original. Ambas apresentaram 12 exportações. Nenhuma foi incorporada. [URLs, revisões, hashes e diferenças](../references/wcd-usbss-public-source-review-2026-12-31.json).

Two additional public versions were compiled for ARM64. Both matched the 12 exports, but their imports differed. Neither was incorporated. No device test occurred.

Mais seis revisões públicas foram examinadas. Uma compilou em ARM64 e apresentou 52 das 68 importações do original. As outras cinco ficaram incompletas por cabeçalhos ausentes no ambiente de comparação. Nenhuma foi incorporada. Os arquivos e as revisões constam no [registro de pesquisa](../references/wcd-usbss-public-source-review-2026-12-31.json).

Six further public revisions were examined. One built for ARM64 with 52 of the stock module's 68 imports. Five builds were incomplete because headers were unavailable in the comparison environment. None was incorporated.
