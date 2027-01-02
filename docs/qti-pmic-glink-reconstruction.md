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

## Sondagem de tipos / Type visibility probe

A compilação de `drivers/base/core.c` reproduziu os CRCs originais de `get_device` e `put_device`. Os testes com diferentes conjuntos de cabeçalhos demonstram que a visibilidade dos tipos altera os CRCs. A sonda de registro PMIC no contexto do núcleo gerou `0x8db27e82`, ainda diferente de `0xb0110b62`. Essa sonda usa uma função de diagnóstico e não modifica a candidata. O CRC da candidata permanece `0xe4412139`. Cabeçalhos privados do núcleo não foram incorporados ao driver.

Building `drivers/base/core.c` reproduced the stock `get_device` and `put_device` CRCs. Probes with different header sets show that type visibility changes CRCs. The PMIC registration probe in the core context generated `0x8db27e82`, still different from `0xb0110b62`. The probe uses a diagnostic function and leaves the candidate unchanged. Its CRC remains `0xe4412139`. Private kernel headers were not added to the driver.

[Resultados / Results](../validation/qti-pmic-glink-type-visibility.json) · [Fontes examinadas / Reviewed sources](../references/nx809j-provider-research/sources.json) · [Sonda / Probe](../tools/probe_qti_pmic_glink_types.sh) · [Documentação Linux](https://docs.kernel.org/kbuild/gendwarfksyms.html)

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
STOCK_MODULES=/path/verified-original-modules OUT=/path/new-type-review \
bash tools/probe_qti_pmic_glink_types.sh
~~~

## Prefixos KCFI · comparação de objetos / Object comparison

Dois builds limpos do objeto ARM64 produziram bytes idênticos. Os 14 prefixos KCFI identificáveis coincidem com o original. Os CRCs gerados pelo compilador coincidem em duas das três exportações. `pmic_glink_register_client` continua divergente. O prefixo KCFI dessa função coincide em `0x0453bee1`, o que oferece evidência adicional sobre a assinatura de chamada. A verificação não estabelece a disposição integral das estruturas nem resolve o CRC. O compilador emitiu um aviso de redefinição de `pr_fmt` causado pela inclusão antecipada de `linux/of.h`. Nenhum módulo foi ligado ou instalado nesta revisão.

Two clean ARM64 object builds produced identical bytes. All 14 identifiable KCFI prefixes match stock. Two of three compiler-generated export CRCs match. `pmic_glink_register_client` still differs. Its KCFI prefix matches at `0x0453bee1`, providing additional evidence about the calling signature. Structure layout and the export CRC remain unresolved. The compiler reported a `pr_fmt` redefinition warning caused by the early inclusion of `linux/of.h`. No module was linked or installed in this review.

[Resumo / Report](../validation/qti-pmic-glink-kcfi-review/report.json) · [Prefixos / Prefixes](../validation/qti-pmic-glink-kcfi-review/kcfi.json) · [Exportações / Exports](../validation/qti-pmic-glink-kcfi-review/export-kcfi.json) · [Fontes / Sources](../references/nx809j-qti-pmic-glink/sources.json)

Use o kernel preparado com o `.config` registrado, Clang Android 12833971 e uma pasta de saída nova. / Use the prepared kernel configuration, Android Clang 12833971 and a new output directory.

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
STOCK=/path/qti_pmic_glink.ko TEST_PYTHON=/path/python3 OUT=/path/new-review \
bash tools/build_qti_pmic_glink_kcfi_review.sh
~~~

## Registro, envio e remoção / Registration, write and unregister

A comparação ARM64 emulou 7.680 cenários de registro, 3.456 de envio e 8 de remoção. As saídas, chamadas modeladas e campos verificados coincidiram. O registro inclui busca em listas vazias, com outro dispositivo e com o dispositivo correspondente após outro, IDs nos limites de inteiro assinado e falhas de alocação e IDR. Os testes verificam também os vínculos da lista de clientes após o registro.

O modelo substitui transporte RPMsg, IDR, alocação, travas e logs. A opção de falhar deliberadamente o kernel em erro de envio, a concorrência, o firmware remoto e a operação física seguem sem teste. Os valores de layout vêm de um objeto compilado com a fonte e a configuração locais. Os bytes comparados do código original dão suporte aos offsets usados pelas rotinas, sem provar todo o ABI. O CRC de `pmic_glink_register_client` continua divergente. Nenhum módulo foi instalado.

ARM64 emulation compared 7,680 registration, 3,456 write and 8 unregister cases. Returns, modeled calls and checked fields matched. Registration covers empty lists, a different device, a matching device after another, signed integer ID boundaries, and allocation and IDR failures. Client list links are checked after registration.

The model replaces RPMsg transport, IDR, allocation, locks and logging. Crash-on-send-error, concurrency, remote firmware and hardware remain untested. Layout values come from a compiled object using the local source and configuration. Compared stock code bytes support the offsets used by the routines, without establishing the complete ABI. The registration CRC still differs. No module was installed.

[Registro / Registration](../validation/qti-pmic-glink-behavior-review/register.json) · [Envio e remoção / Write and unregister](../validation/qti-pmic-glink-behavior-review/io.json) · [Sonda de layout / Layout probe](../tools/probe_qti_pmic_glink_layout.c)

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
STOCK=/path/qti_pmic_glink.ko TEST_PYTHON=/path/python3 OUT=/path/new-review \
bash tools/build_qti_pmic_glink_behavior_review.sh
~~~
