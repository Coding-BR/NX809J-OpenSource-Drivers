# qti_pmic_glink · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Comparação parcial offline com CRC de exportação divergente.** O módulo coincidiu em 15/15 símbolos de função, 61/61 CRCs de importação e nas seções e relocações verificadas. Foram comparados 3 nomes de exportação. As dependências declaradas coincidem e a assinatura PKCS#7 local Coding-BR foi verificada.

Passaram 5 verificações simuladas de notificações de reinício SSR e PDR. O CRC exportado de pmic_glink_register_client diverge. O original usa 0xb0110b62 e o candidato usa 0xe4412139. A ABI de registro ainda precisa ser resolvida. A atribuição dos símbolos de logging IPC também foi inferida. O hardware e a aceitação pelo kernel seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Partial offline comparison with a differing export CRC.** The module matched 15/15 function symbols, 61/61 import CRCs and the checked sections and relocations. 3 export names were compared. Declared dependencies match and the local Coding-BR PKCS#7 signature was verified.

5 simulated ssr and pdr restart notification checks passed. The pmic_glink_register_client export CRC differs. The original uses 0xb0110b62 and the candidate uses 0xe4412139. The registration ABI remains unresolved. IPC logging symbol ownership was also inferred. Hardware and kernel acceptance remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-qti-pmic-glink/SOURCE.md) · [Código / Code](../drivers/qti-pmic-glink/) · [Auditoria / Audit](../validation/qti-pmic-glink-candidate.json) · [Funções / Functions](../validation/qti-pmic-glink-functions.json) · [Seções / Sections](../validation/qti-pmic-glink-runtime.json) · [Certificado / Certificate](../certificates/coding-br-qti-pmic-glink.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti_pmic_glink.ko OUT=/path/new-output PROVIDER_DIR=/path/providers \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qti_pmic_glink.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.

### Revisão da configuração / Configuration review

Uma segunda compilação usou uma configuração preparada a partir da coleta do aparelho. O CRC de registro continuou `0xe4412139` frente a `0xb0110b62` do original. Os 15 bytes de função e as seções normalizadas continuaram coincidentes. A preparação desabilitou Rust por falta da cadeia compatível e utilizou uma lista vazia de módulos protegidos somente no ambiente temporário de compilação. A configuração não é idêntica à do aparelho. Nenhum CRC foi sobrescrito. [Registro](../validation/qti-pmic-glink-config-review.json).

A second build used a configuration prepared from the device capture. The registration CRC remained `0xe4412139` versus stock `0xb0110b62`. All 15 function byte sequences and normalized sections still matched. Preparation disabled Rust because the matching toolchain was unavailable and used an empty protected-module list only in the temporary build environment. The configuration is not identical to the device's. No CRC was overridden. [Record](../validation/qti-pmic-glink-config-review.json).
