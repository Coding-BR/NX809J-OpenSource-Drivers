# UFS Crypto e Qualcomm ICE / UFS Crypto and Qualcomm ICE

**Atualização / Update** · [Comparação estrita com provedores reconstruídos](strict-provider-upgrades.md). As descrições anteriores abaixo registram o estado histórico. / The descriptions below record the earlier state.

## Português

As candidatas `ufshcd-crypto-qti` e `qcom_ice` foram compiladas para ARM64 a partir das fontes públicas OnePlus SM8850, com ajustes locais de caminhos de inclusão e Kbuild. A origem e os hashes de cada arquivo estão nos registros de fontes de cada candidata. O código permanece experimental para o NX809J.

| Comparação offline | UFS Crypto | Qualcomm ICE |
| --- | --- | --- |
| Funções com bytes e chamadas externas diretas coincidentes | 5/5 | 17/17 |
| CRCs de importação coincidentes | 15/15 | 42/42 |
| Exportações com CRC e prefixo KCFI coincidentes | 1/1 | 9/9 |
| Seções de runtime normalizadas e dependências | coincidem | coincidem |

Os 12 CRCs do kernel usados pelo UFS e os 32 usados pelo ICE foram gerados de objetos das fontes do kernel. Os três imports ICE do UFS foram comparados às exportações da candidata ICE compilada. Para os dez imports SCM/QTEE do ICE, uma sonda de tipos gerou CRCs a partir das declarações públicas e os valores foram comparados com a referência original. A sonda não implementa nem substitui SCM ou QTEE. A origem das exportações QTEE foi inferida a partir da interface e do módulo original.

A validação de ponta a ponta depende das implementações SCM/QTEE e do kernel efetivo do aparelho. Nenhuma candidata foi assinada, instalada ou testada no telefone nesta etapa. A comparação de código e ABI não comprova funcionamento do armazenamento criptografado em hardware.

[Fontes UFS](../references/nx809j-ufshcd-crypto-qti-source-abi/evidence.json) · [Fontes ICE](../references/nx809j-qcom-ice-source-abi/evidence.json) · [Código UFS](../drivers/ufshcd-crypto-qti/) · [Código ICE](../drivers/qcom_ice/)

[Relatório UFS](../validation/source-abi/ufshcd-crypto-qti/report.json) · [Funções UFS](../validation/source-abi/ufshcd-crypto-qti/functions.json) · [Runtime UFS](../validation/source-abi/ufshcd-crypto-qti/runtime.json) · [KCFI UFS](../validation/source-abi/ufshcd-crypto-qti/kcfi.json)

[Relatório ICE](../validation/source-abi/qcom-ice/report.json) · [Funções ICE](../validation/source-abi/qcom-ice/functions.json) · [Runtime ICE](../validation/source-abi/qcom-ice/runtime.json) · [KCFI ICE](../validation/source-abi/qcom-ice/kcfi.json)

## English

The `ufshcd-crypto-qti` and `qcom_ice` candidates were built for ARM64 from public OnePlus SM8850 sources, with local include-path and Kbuild adjustments. Source locations and hashes are recorded in each candidate's evidence file. The code remains experimental for NX809J.

UFS matches 5/5 functions, 15/15 import CRCs and 1/1 exports with KCFI. ICE matches 17/17 functions, 42/42 import CRCs and 9/9 exports with KCFI. Normalized runtime sections and dependencies match for both. The 12 UFS and 32 ICE kernel CRCs were generated from kernel source objects. Three UFS imports were checked against exports of the source-built ICE candidate. Ten ICE SCM/QTEE imports were checked using CRCs generated from public type declarations and compared with the original reference. The type probe does not implement SCM or QTEE. QTEE export ownership was inferred from the interface and original module.

End-to-end validation still depends on SCM/QTEE implementations and the device kernel. Neither candidate was signed, installed or tested on the phone in this step. Code and ABI matching do not establish encrypted-storage operation on hardware.

## Reprodução / Reproduction

Use a prepared ARM64 kernel build environment, Android Clang 19 r536225, `modprobe` and Python with pyelftools. Use a new output directory. / Use a fresh output directory.

~~~sh
python3 tools/build_source_diagnostic.py --module ufshcd-crypto-qti \
  --reference nx809j-ufshcd-crypto-qti-source-abi \
  --kernel-source /path/kernel_platform/common --kernel-out /path/prepared-kernel-output \
  --stock /path/original-modules/ufshcd-crypto-qti.ko \
  --provider-directory /path/original-modules \
  --test-python /path/venv/bin/python3 --output /path/new-output
~~~

A revisão posterior também compilou o objeto SCM/QTEE e confirmou os dez CRCs de exportação. A implementação SCM permanece parcial. / A subsequent review compiled the SCM/QTEE object and confirmed all ten export CRCs. The SCM implementation remains partial. [Revisão adicional / Additional review](ice-scm-source-review.md).

### Emulação UFS / UFS emulation

Foram comparados 56 cenários dos callbacks e 64 cenários de inicialização. Retornos, chamadas modeladas, campos do perfil e buffers sintéticos coincidiram. A emulação modela MMIO, alocações e serviços ICE. Não exercita o hardware. / The 56 callback and 64 initialization scenarios matched for returns, modeled calls, profile fields and synthetic buffers. MMIO, allocation and ICE services are modeled. Hardware remains untested.

[Callbacks](../validation/source-abi/ufshcd-crypto-qti/emulation-callbacks.json) · [Inicialização / Initialization](../validation/source-abi/ufshcd-crypto-qti/emulation-initialization.json)
