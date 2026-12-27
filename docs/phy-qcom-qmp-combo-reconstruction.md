# phy-qcom-qmp-combo · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Reconstrução parcial, sem instalação.** O PHY combina USB 3 e DisplayPort. A candidata inclui a configuração SM8850 e o alias `qcom,canoe-qmp-usb3-dp-phy`.

- Dois builds limpos produziram o SHA-256 `ca9cd0c11d64b86db90eced52ade04e16d4e6d27a9aeab60a3218f82a47d18b4`.
- Os 61/61 CRCs de importação e os aliases coincidem. Os CRCs vieram da tabela diagnóstica usada na compilação.
- Coincidem as 117 entradas USB, os offsets V8, a disposição dos registradores e as referências da configuração SM8850.
- Passaram 1.821 cenários ARM64 emulados. São 126 de modo, 210 de falha ou contagem de inicialização, 9 de sequência de clock, 144 de USB, 576 de inicialização comum, 216 do ciclo USB, 36 de tabelas DisplayPort e 504 de energia em tempo de execução.
- Os testes de USB incluem timeout e falhas de clock. Os testes de DisplayPort simulam os callbacks. Os testes de energia simulam o domínio genérico e os registradores.
- Apenas 9/39 funções originais têm bytes brutos idênticos. Essa comparação não normaliza relocações. As seções de código e dados ainda diferem. O prefixo de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`.

O original altera `GENPD_FLAG_ALWAYS_ON` e `GENPD_FLAG_ACTIVE_WAKEUP` durante a suspensão e retomada. A candidata reproduz esse comportamento para um domínio genérico. O código verifica a presença do domínio, porém pressupõe que ele seja um domínio genérico válido. A alteração pode afetar outros consumidores do mesmo domínio e exige revisão da plataforma e da concorrência antes de qualquer uso.

Os caminhos de probe, Type-C e os callbacks reais de DisplayPort seguem em revisão. A aceitação pelo kernel e o comportamento físico permanecem sem teste. O módulo não foi carregado, assinado ou instalado.

[Fontes](../references/nx809j-phy-qcom-qmp-combo/SOURCE.md) · [Código](../drivers/phy_qcom_qmp_combo/) · [Auditoria](../validation/phy-qcom-qmp-combo-trial.json) · [Dados](../validation/phy-qcom-qmp-combo-data-check.json) · [Modo e falhas](../validation/phy-qcom-qmp-combo-emulation.json) · [Clock](../validation/phy-qcom-qmp-combo-clock-test.json) · [USB](../validation/phy-qcom-qmp-combo-usb-test.json) · [Inicialização comum](../validation/phy-qcom-qmp-combo-common-test.json) · [Ciclo USB](../validation/phy-qcom-qmp-combo-lifecycle-test.json) · [DisplayPort](../validation/phy-qcom-qmp-combo-dp-test.json) · [Energia](../validation/phy-qcom-qmp-combo-runtime-test.json) · [Layout do domínio](../validation/phy-qcom-qmp-combo-domain-layout.json) · [Reprodução](../validation/phy-qcom-qmp-combo-reproducibility.json)

A compilação offline é repetida com `tools/build_phy_qcom_qmp_combo.sh`. Defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e `TEST_PYTHON`. Use um diretório de saída novo. O layout do domínio pode ser conferido com `tools/check_phy_qcom_qmp_combo_domain_layout.sh` usando as variáveis do kernel. Os scripts não acessam o aparelho.

## English

**Partial reconstruction, without installation.** This PHY combines USB 3 and DisplayPort. The candidate includes the SM8850 configuration and `qcom,canoe-qmp-usb3-dp-phy` alias.

- Two clean builds produced SHA-256 `ca9cd0c11d64b86db90eced52ade04e16d4e6d27a9aeab60a3218f82a47d18b4`.
- All 61/61 import CRCs and aliases match. The build used the diagnostic symbol table for CRCs.
- The 117 USB entries, V8 offsets, register layout and SM8850 configuration references match.
- 1,821 ARM64 emulation scenarios passed. They cover 126 mode, 210 initialization failure or reference-count, 9 clock sequence, 144 USB, 576 common initialization, 216 USB lifecycle, 36 DisplayPort table and 504 runtime power cases.
- USB tests include timeouts and clock failures. DisplayPort tests mock callbacks. Runtime PM tests simulate a generic domain and registers.
- Only 9/39 original functions have identical raw bytes. This comparison does not normalize relocations. Code and data sections still differ. The `vermagic` prefix differs and BTF was unavailable without `vmlinux`.

The original changes `GENPD_FLAG_ALWAYS_ON` and `GENPD_FLAG_ACTIVE_WAKEUP` during suspend and resume. The candidate reproduces that behavior for a generic domain. The code checks that a domain exists and assumes it is a valid generic domain. Changing it can affect other consumers of the same domain and requires platform and concurrency review before use.

Probe, Type-C and the real DisplayPort callbacks remain under review. Kernel acceptance and physical behavior remain untested. The module was never loaded, signed or installed.

[Sources](../references/nx809j-phy-qcom-qmp-combo/SOURCE.md) · [Code](../drivers/phy_qcom_qmp_combo/) · [Audit](../validation/phy-qcom-qmp-combo-trial.json) · [Data](../validation/phy-qcom-qmp-combo-data-check.json) · [Mode and failures](../validation/phy-qcom-qmp-combo-emulation.json) · [Clock](../validation/phy-qcom-qmp-combo-clock-test.json) · [USB](../validation/phy-qcom-qmp-combo-usb-test.json) · [Common initialization](../validation/phy-qcom-qmp-combo-common-test.json) · [USB lifecycle](../validation/phy-qcom-qmp-combo-lifecycle-test.json) · [DisplayPort](../validation/phy-qcom-qmp-combo-dp-test.json) · [Power](../validation/phy-qcom-qmp-combo-runtime-test.json) · [Domain layout](../validation/phy-qcom-qmp-combo-domain-layout.json) · [Reproducibility](../validation/phy-qcom-qmp-combo-reproducibility.json)

Repeat the offline build with `tools/build_phy_qcom_qmp_combo.sh`. Set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` and `TEST_PYTHON`. Use a new output directory. Check the domain layout with `tools/check_phy_qcom_qmp_combo_domain_layout.sh` using the kernel variables. The scripts do not access the phone.
