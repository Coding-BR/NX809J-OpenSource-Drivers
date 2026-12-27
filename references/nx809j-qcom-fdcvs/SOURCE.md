# qcom_fdcvs · Fontes / Sources

## Português

O código em [drivers/qcom_fdcvs](../../drivers/qcom_fdcvs/) foi escrito para esta reconstrução a partir da análise do módulo original coletado no NX809J. Não foi localizada uma implementação pública correspondente de FDCVS nas fontes consultadas. A licença declarada pelo candidato é GPL-2.0-only.

O binário de referência tem SHA-256 `50d128d11a41e17de6c37898a62e657cc50661275fdd98b138087da6c348e214`. Foram examinados os seis callbacks de plataforma e sysfs com Ghidra via REA, os símbolos ELF, as strings, as relocações e as instruções ARM64. O layout privado observado coloca o ponteiro QMP em 0x30, os perfis em 0x38 e 0x3c, o intervalo em 0x40 e os tempos em 0x48 e 0x50. O tamanho observado é 0x58.

A interface QMP usa o [cabeçalho público do Linux v6.12](https://github.com/torvalds/linux/blob/v6.12/include/linux/soc/qcom/qcom_aoss.h). O cabeçalho preparado é idêntico ao upstream, com SHA-256 `961064c9fc90153bc07a2fba580cf6a9c25513f8d48b1a0e17bf4f75e815ba28`. A configuração de compilação habilita as declarações QMP.

A implementação preserva o comportamento observado quando o envio falha. O atributo retorna a contagem de bytes, o perfil solicitado é atualizado e o perfil ativo permanece inalterado. Esse comportamento foi comparado em emulação e merece revisão antes de qualquer uso físico.

## English

The [candidate](../../drivers/qcom_fdcvs/) was written for this reconstruction from analysis of the original NX809J module. No matching public FDCVS implementation was found among the sources reviewed. The candidate declares GPL-2.0-only.

The reference binary has SHA-256 `50d128d11a41e17de6c37898a62e657cc50661275fdd98b138087da6c348e214`. Six platform and sysfs callbacks were examined with Ghidra through REA, along with ELF symbols, strings, relocations and ARM64 instructions. The observed private layout places the QMP pointer at 0x30, profiles at 0x38 and 0x3c, the interval at 0x40 and timestamps at 0x48 and 0x50. The observed size is 0x58.

The QMP interface uses the [Linux v6.12 public header](https://github.com/torvalds/linux/blob/v6.12/include/linux/soc/qcom/qcom_aoss.h). The prepared header matches upstream with SHA-256 `961064c9fc90153bc07a2fba580cf6a9c25513f8d48b1a0e17bf4f75e815ba28`. The build enables the QMP declarations.

The candidate preserves the observed behavior on send failure. The attribute returns the byte count, the requested profile changes and the active profile remains unchanged. This behavior was compared in emulation and warrants review before physical use.

[Symbol map](symbol-map.json) · [Audit](../../validation/qcom-fdcvs-candidate.json)
