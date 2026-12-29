# Auditoria de CRCs do Kbuild / Kbuild CRC audit

A ferramenta de reconstrução agora lê os registros `#SYMVER` produzidos pelo Kbuild para cada objeto. A execução isolada de `gendwarfksyms` com um subconjunto de símbolos pode alterar a expansão dos tipos e gerar CRCs diferentes.

A [auditoria](../validation/kbuild-crc-audit.json) conferiu 117 relatórios e 243 objetos, sem divergências nos CRCs de kernel registrados como provenientes de fonte. O resultado cobre os relatórios presentes nessa rodada. A auditoria não verifica a implementação de módulos fornecedores nem a execução no aparelho.

Para repetir, use a árvore de kernel e a configuração preparadas para a compilação offline. Gere a lista com `python3 tools/audit_kbuild_import_crcs.py --validation validation --targets /caminho/targets.txt`. Compile os objetos listados com Kbuild, `KBUILD_GENDWARFKSYMS_STABLE=1` e `KBUILD_SYMTYPES=1`. Depois execute `python3 tools/audit_kbuild_import_crcs.py --validation validation --kernel-out /caminho/kernel-out --output /caminho/audit.json`. A ferramenta retorna erro se faltar um CRC ou houver divergência.

## Novas candidatas

| Módulo | Funções em bytes iguais | CRCs de importação | Exportações |
|---|---:|---:|---:|
| [sg](../references/nx809j-boot-candidates/sg.json) | 37/37 | 95/95 | 0 |
| [phy-qcom-ufs](../references/nx809j-boot-candidates/phy-qcom-ufs.json) | 26/26 | 41/41 | 22/22 |
| [phy-qcom-ufs-qrbtc-sdm845](../references/nx809j-boot-candidates/phy-qcom-ufs-qrbtc-sdm845.json) | 12/12 | 20/20 | 0 |
| [phy-qcom-ufs-qmp-v4-canoe](../references/nx809j-boot-candidates/phy-qcom-ufs-qmp-v4-canoe.json) | 18/18 | 27/27 | 0 |
| [spmi-pmic-arb](../references/nx809j-boot-candidates/spmi-pmic-arb.json) | 87/87 | 56/56 | 1/1 |
| [llcc-qcom](../references/nx809j-boot-candidates/llcc-qcom.json) | 17/17 | 27/27 | 8/8 |
| [socinfo](../references/nx809j-boot-candidates/socinfo.json) | 67/67 | 31/31 | 13/13 |

As sete passaram também na comparação de seções normalizadas. As variantes QRBTC e QMP usam exportações geradas da fonte de `phy-qcom-ufs`. As revisões e os hashes estão nos manifestos. Quando o arquivo local difere da referência apenas por linhas em branco, o manifesto registra os dois hashes e a diferença. Todas permanecem sem assinatura e sem teste no aparelho.

## English

The build uses the complete Kbuild export version records. The audit found no mismatches across 117 reports and 243 kernel objects. Seven new candidates matched function bytes, normalized runtime sections and import CRCs offline. The two UFS variants depend on source-built `phy-qcom-ufs` exports. No device installation or testing occurred.
