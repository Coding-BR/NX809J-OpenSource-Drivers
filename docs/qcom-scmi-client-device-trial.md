# qcom_scmi_client · NX809J

## Português

O cliente SCMI Coding-BR iniciou em 02/01/2027 com SELinux Enforcing. O Build ID ativo corresponde à candidata assinada. O driver vinculou os nós `/soc/qcom,cpucp-scmi/protocol@80` e `/soc/qcom,pdp-scmi/protocol@80`. Os nove dependentes observados permaneceram carregados, incluindo a biblioteca PMU. LLCC e sua PMU conservaram seus Build IDs. Não apareceram marcadores de erro correspondentes no log consultado.

As duas compilações foram idênticas. Coincidiram 5/5 corpos de função, 6/6 CRCs de importação, 2/2 exportações e 5/5 marcas KCFI. O runtime normalizado coincidiu. A simulação ARM64 cobriu 24 consultas e comparou também o comportamento de limite compilado. Transferências SCMI e suspensão/retomada permanecem sem teste direto.

O TWRP verificou os backups e gravou somente `vendor_boot_a` e `vbmeta_a` após autorização. A leitura confirmou os hashes. A imagem alterou somente o módulo pretendido no ramdisk. O par anterior está preservado no computador. Os números `scmi_dev.N` variam entre inicializações, por isso a verificação usa os caminhos dos nós.

## English

The signed Coding-BR SCMI client booted with SELinux Enforcing and bound the CPUCP and PDP protocol nodes listed above. Nine observed consumers remained loaded. The previous LLCC and LLCC PMU identities were preserved. No matching kernel error markers were found.

Two builds were identical. All five function bodies, six import CRCs, two exports and five KCFI tags matched. Normalized runtime matched. Twenty-four ARM64 lookup cases and the compiled boundary behavior were compared. SCMI transfers and suspend/resume remain untested directly.

The authorized TWRP trial wrote only the two specified partitions and verified readback. The previous pair is retained externally. Device numbers can change across boots, so binding is checked by device-tree node.

## Evidências / Evidence

- [Candidata](../validation/qcom-scmi-client-candidate-20270102.json) · [Aparelho](../validation/qcom-scmi-client-device-result-20270102.json) · [Comparações](../validation/qcom-scmi-client-preflight-20270102/)
- [Fontes](../references/nx809j-qcom-scmi-client-source-abi/) · [Compilação](../tools/rebuild_qcom_scmi_client_preflight.py) · [Simulação](../tools/test_qcom_scmi_client_arm64.py)
- [Preparação](../tools/prepare_qcom_scmi_client_boot_trial.py) · [TWRP](../tools/qcom_scmi_client_boot_trial.sh) · [Sonda](../tools/probe_qcom_scmi_client_boot_trial.py)
- [Certificado público](../certificates/coding-br-qcom-scmi-client.pem)

A restauração requer autorização específica e o par anterior verificado na mesma pasta do script no TWRP. Use `sh trial.sh --authorized-scmi-restore` e confira os hashes antes de reiniciar. O armazenamento temporário do TWRP pode ser perdido ao reiniciar.
