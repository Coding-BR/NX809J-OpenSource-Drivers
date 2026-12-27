# Registro de drivers e fontes / Driver and source log

Este registro vincula cada candidato às fontes e ao resultado observado. O painel mostra o estado atual do aparelho. / This log links each candidate to its sources and observed result. The dashboard shows the current device state.

| Driver | Estado / Status | Fontes / Sources | Evidências / Evidence |
|---|---|---|---|
| `qcom-rng` | 🟡 Offline, 26/26 CRCs e 12/12 funções / Offline | [Linux v6.12.23](../references/linux-qcom-rng/SOURCE.md) · [Código](../drivers/qcom_rng/) | [Auditoria](qcom-rng-reconstruction.md) |
| `phy-qcom-eusb2-repeater` | 🟡 Offline, 21/21 CRCs e 7/7 funções / Offline | [Linux v6.12.23](../references/linux-phy-qcom-eusb2-repeater/SOURCE.md) · [Código](../drivers/phy_qcom_eusb2_repeater/) | [Auditoria](phy-qcom-eusb2-repeater-reconstruction.md) |
| `phy-generic` | 🟡 Offline, 13/14 funções idênticas, emulação parcial / Offline, scoped emulation | [Linux v6.12.23](../references/linux-phy-generic/SOURCE.md) · [Código](../drivers/phy_generic/) | [Auditoria](phy-generic-reconstruction.md) |
| `ledtrig-pattern` | 🟢 Boot, identidade e registro / Boot, identity and registration | [Linux v6.12.23](../references/linux-ledtrig-pattern/SOURCE.md) · [Código](../drivers/ledtrig_pattern/) | [Ensaio](ledtrig-pattern-device-trial.md) · [Testes e limites](ledtrig-pattern-reconstruction.md) |
| `reboot-mode` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-reboot-mode/SOURCE.md) · [Código](../drivers/reboot_mode/) | [Ensaio](reboot-mode-device-trial.md) · [Testes e limites](reboot-mode-reconstruction.md) |
| `stm_p_ost` | 🟢 Boot e identidade / Boot and identity | [Qualcomm v2 e v3, cabeçalho Linux](../references/qualcomm-stm-p-ost/SOURCE.md) · [Código adaptado](../drivers/stm_p_ost/) | [Ensaio](stm-p-ost-device-trial.md) · [Reconstrução](stm-p-ost-reconstruction.md) |
| `stm_heartbeat` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-stm-heartbeat/SOURCE.md) · [Código](../drivers/stm_heartbeat/) | [Ensaio](stm-heartbeat-device-trial.md) |
| `stm_ftrace` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-stm-ftrace/SOURCE.md) · [Código](../drivers/stm_ftrace/) | [Ensaio](stm-ftrace-device-trial.md) |
| `stm_p_ost` entrega / delivery | ⚪ Pendente / Pending | [Plano e limites](stm-p-ost-reconstruction.md) | Nenhum vínculo ativado no ensaio de boot / No source linked during boot trial |

## Atualização contínua / Ongoing updates

Ao encontrar uma nova fonte, registre o endereço, versão ou commit, licença, hash e arquivo local. Indique se foi usada ou apenas consultada. Ao validar um driver, atualize este registro, o README, o painel e o relatório do driver com os resultados, limites e evidências. Preserve o estado pendente de funções ainda não testadas.

When a new source is found, record its URL, version or commit, license, hash and local file. Mark whether it was used or reviewed. After a driver passes validation, update this log, the README, dashboard and driver report with results, limitations and evidence. Keep untested functions marked pending.
