> [Nova comparação com a cadeia Remoteproc atualizada / New comparison with the updated Remoteproc chain](qcom-sysmon-source-chain.md)

# Sysmon e provedores · ABI por fontes / Sysmon and providers · Source ABI

[Português](#português) · [English](#english)

> A [nova variante remoteproc](rproc-qcom-common-ssr-order.md) alcançou 48/48 funções e runtime coincidente. Os CRCs GLINK do Remoteproc agora vêm de módulos compilados de fonte, com GLINK principal parcial. / The new remoteproc variant matched 48/48 functions and runtime. Remoteproc now uses source-built GLINK CRCs, with the main GLINK still partial.

## Português

A compilação offline de `qcom_sysmon` usa 40 CRCs gerados do kernel e 10 exportações geradas dos candidatos QMI e remoteproc. Os 50/50 imports, 4/4 exports e 4/4 prefixos KCFI coincidem com o original. As 21/21 funções coincidem em bytes e a comparação de seções normalizadas passou. Doze verificações do esquema SSCTL passaram no computador.

| Candidato | CRCs de importação | Exportações | Funções em bytes | KCFI de funções exportadas |
|---|---:|---:|---:|---:|
| `qmi_helpers` | 38/38 | 13/13 | 21/21 | 12/12 |
| `rproc_qcom_common` | 82/82 | 22/22 | 43/48 | 18/18 |
| `qcom_sysmon` | 50/50 | 4/4 | 21/21 | 4/4 |

O QMI usa 38 CRCs do kernel. O remoteproc usa 74 CRCs do kernel e oito CRCs dos módulos originais GLINK, SMD e SMEM. Sua comparação de seções normalizadas falhou. A normalização de chamadas internas eleva a contagem a 44/48 funções. Os quatro callbacks SSR passaram em dez cenários emulados com timers e notificadores simulados. Isso cobre os cenários registrados e não prova equivalência integral do remoteproc. Oito cenários QMI também coincidiram.

Os módulos não foram instalados nesta rodada. A aceitação pelo kernel, a comunicação real com firmware e a operação física continuam sem validação nesta compilação. O histórico de ensaios anteriores está separado nos relatórios de cada driver.

[Fontes e hashes](../references/nx809j-qcom-sysmon-abi-rebuilt/SOURCE.md) · [Relatório](../validation/source-abi/qcom-sysmon/report.json) · [Emulação SSR](../validation/source-abi/qcom-sysmon/rproc-ssr-emulation.json) · [Emulação QMI](../validation/source-abi/qcom-sysmon/qmi-emulation.json)

## English

The offline `qcom_sysmon` build uses 40 kernel-generated CRCs and 10 exports generated from the QMI and remoteproc candidates. All 50 imports, 4 exports and 4 KCFI prefixes match the original. All 21 functions match in bytes and normalized section comparison passed. Twelve SSCTL schema checks passed on the host.

| Candidate | Import CRCs | Exports | Raw function matches | Exported function KCFI |
|---|---:|---:|---:|---:|
| `qmi_helpers` | 38/38 | 13/13 | 21/21 | 12/12 |
| `rproc_qcom_common` | 82/82 | 22/22 | 43/48 | 18/18 |
| `qcom_sysmon` | 50/50 | 4/4 | 21/21 | 4/4 |

QMI uses 38 kernel CRCs. Remoteproc uses 74 kernel CRCs and eight CRCs from original GLINK, SMD and SMEM modules. Its normalized section comparison failed. Normalizing internal calls raises the count to 44/48 functions. The four SSR callbacks passed ten emulated cases with mocked timers and notifiers. These cases do not establish complete remoteproc equivalence. Eight QMI cases also matched.

No modules were installed in this round. Kernel acceptance, real firmware communication and physical operation remain unverified for this build. Earlier device trials are recorded separately in each driver’s reports.

[Sources and hashes](../references/nx809j-qcom-sysmon-abi-rebuilt/SOURCE.md) · [Report](../validation/source-abi/qcom-sysmon/report.json) · [SSR emulation](../validation/source-abi/qcom-sysmon/rproc-ssr-emulation.json) · [QMI emulation](../validation/source-abi/qcom-sysmon/qmi-emulation.json)

## Reprodução / Reproduction

~~~sh
python3 tools/build_qcom_sysmon_source_abi.py \
  --kernel-source /path/kernel_platform/common \
  --kernel-out /path/prepared-kernel-output \
  --stock-dir /path/original-modules \
  --test-python /path/venv/bin/python3 \
  --output /path/new-output
~~~

Android Clang 19 r536225, ferramentas Kbuild ARM64, `modprobe`, compilador C do host, Python com pyelftools e Unicorn. O diretório de saída deve ser novo. / Requires Android Clang 19 r536225, ARM64 Kbuild tools, `modprobe`, a host C compiler, and Python with pyelftools and Unicorn. The output directory must be new.
