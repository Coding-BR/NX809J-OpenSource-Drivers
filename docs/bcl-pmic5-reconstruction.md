# bcl_pmic5 · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O módulo monitora limites de corrente e tensão da bateria por meio do PMIC. As 20 funções, 39 CRCs de importação, exportações, dependências e seções e relocações normalizadas coincidem com o original. Seis verificações de conversão de tensão passaram no computador. A assinatura PKCS#7 local Coding-BR foi verificada.

A fonte OnePlus foi ajustada para retirar a seleção de recursos específicos desse fabricante. O auxiliar térmico também teve a chamada de limites `set_trips` removida na mudança de modo, conforme as instruções do módulo original. Esse comportamento afeta o controle térmico e requer revisão antes de testes físicos. A propriedade dos símbolos de registro IPC foi inferida como `qcom_ipc_logging`, cujo binário está indisponível para comparação direta. O prefixo de versão em vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o funcionamento com o PMIC seguem sem teste. Nada foi instalado ou gravado no aparelho.

## English

**Offline comparison passed, with ABI review pending.** The module monitors battery current and voltage limits through the PMIC. All 20 functions, 39 import CRCs, exports, dependencies, and normalized sections and relocations match the original. Six host voltage-conversion checks passed. The local Coding-BR PKCS#7 signature was verified.

The OnePlus source was adjusted to remove its vendor-specific feature selection. The thermal helper's `set_trips` call during mode changes was also removed to match the original module's instructions. This affects thermal control and requires review before physical testing. IPC logging symbol ownership was inferred as `qcom_ipc_logging`, whose binary is unavailable for direct comparison. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and PMIC operation remain untested. Nothing was installed or written to the device.

[Fontes / Sources](../references/nx809j-bcl-pmic5/SOURCE.md) · [Código / Code](../drivers/bcl_pmic5/) · [Auditoria / Audit](../validation/bcl-pmic5-candidate.json) · [Funções / Functions](../validation/bcl-pmic5-function-comparison.json) · [Seções / Sections](../validation/bcl-pmic5-runtime-comparison.json) · [Certificado / Certificate](../certificates/coding-br-bcl-pmic5.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/bcl_pmic5.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_bcl_pmic5.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, Python com pyelftools e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools, and a host C compiler. The script produces an unsigned candidate.
