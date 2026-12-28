# spcom · Reconstrução / Reconstruction

## Português

**Correspondência offline, provedor IPC pendente.** A candidata Qualcomm foi compilada para ARM64 na configuração isolada do kernel 6.12.23. Coincidem 31/31 funções em bytes brutos, 73/73 CRCs de importação, metadados selecionados e seções e relocações normalizadas. A comparação inclui a ordem dos objetos BSS normalizada e as etiquetas de alocação.

A validação de tamanhos de IOCTL passou em 3.036 cenários ARM64, com 12 comandos reconhecidos, tamanhos válidos e inválidos e comandos desconhecidos. Foram comparados o retorno e a ordem dos formatos de log. Os serviços de log foram simulados e os argumentos formatados permanecem sem comparação. Também passaram 25 verificações no computador.

Duas compilações limpas produziram o mesmo binário sem assinatura, SHA-256 `d365ac19354193084216ecdd5206fbd88c7bc9e3d1c5228dece4ca03548a40ee`. O caminho de depuração foi normalizado para permitir a reprodução. O prefixo de vermagic coincide na configuração isolada. BTF foi omitido por falta de vmlinux e os CRCs foram fornecidos pelo conjunto de diagnóstico.

O original declara `qcom_ipc_logging` como dependência. A atribuição dos três símbolos IPC ao provedor permanece inferida. A sondagem independente dos tipos públicos reproduziu os três CRCs, mas o binário do provedor não está na coleta. Carregamento pelo kernel, despacho real de IOCTL e comunicação com firmware permanecem sem teste. Nada foi instalado.

## English

**Offline match, IPC provider pending.** The Qualcomm candidate was built for ARM64 in an isolated 6.12.23 configuration. All 31/31 raw function bodies, 73/73 import CRCs, selected metadata and normalized sections and relocations match. BSS object order and allocation tags are accounted for.

The IOCTL size check passed 3,036 ARM64 scenarios covering 12 recognized commands, valid and invalid sizes, and unknown commands. Return values and log format order were compared. Logging services were mocked and formatted arguments remain unverified. Twenty-five host checks also passed.

Two clean builds produced the same unsigned binary with the SHA-256 shown above. Debug paths were normalized for reproducibility. Vermagic matches in the isolated configuration. BTF was skipped without vmlinux and CRCs came from the diagnostic set.

Stock declares `qcom_ipc_logging` as a dependency. Ownership of the three IPC symbols remains inferred. An independent public-type probe reproduced their CRCs, but the provider binary was absent from the capture. Kernel loading, real IOCTL dispatch and firmware communication remain untested. Nothing was installed.

## Evidências / Evidence

[Resumo](../validation/spcom-qualcomm-offline-review.json) · [Funções](../validation/spcom-qualcomm-offline-functions.json) · [CRCs](../validation/spcom-qualcomm-offline-versions.json) · [Runtime](../validation/spcom-qualcomm-offline-runtime.json) · [Metadados](../validation/spcom-qualcomm-offline-metadata.json) · [ARM64](../validation/spcom-qualcomm-offline-arm64.json) · [Sondagem IPC](../validation/spcom-qualcomm-ipc-type-probe.json) · [Fontes](../references/nx809j-spcom-qualcomm/SOURCE.md) · [Código](../drivers/spcom-qualcomm/)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/spcom.ko OUT=/tmp/spcom-new-review TEST_PYTHON=/path/venv/bin/python \
bash tools/build_spcom_qualcomm.sh
~~~

Use um diretório novo sem espaços ou parênteses e Python com pyelftools e Unicorn. / Use a new directory without spaces or parentheses and Python with pyelftools and Unicorn. O script não acessa o aparelho. / The script does not access the device.
