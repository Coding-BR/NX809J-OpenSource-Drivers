# snd-usb-audio-qmi · Revisão offline / Offline review

## Português

**Candidata com código de todas as 22 funções nomeadas do original.** Inclui registro e remoção da plataforma, tabelas QMI, despacho de solicitações, descritores USB, preparação de anéis e buffers e limpeza. A presença das funções não estabelece equivalência integral. A candidata permanece sem validação física e não foi instalada.

A comparação ARM64 passou em 12.759 cenários auxiliares, 20 de ciclo de vida da plataforma, 62 de despacho QMI e 19 de descritores USB. Os três descritores QMI coincidem recursivamente. Na preparação de recursos, 23/26 cenários coincidiram integralmente. Três diferenças de limpeza foram verificadas separadamente.

A candidata evita a chamada de liberação de buffer nulo, libera a tabela scatterlist quando o mapeamento falha e desfaz o mapeamento do buffer quando a alocação das informações da interface falha. Um teste exclusivo da candidata verifica a rejeição de erro ao obter a scatterlist. A candidata também rejeita índices inválidos e permite limpeza sem serviço criado. O tamanho reservado para a mensagem QMI decodificada é 48 bytes, correspondente à estrutura local, enquanto o original declara 46.

Os 64/64 CRCs importados pela candidata coincidem com o original, que possui 67 importações. As três importações ausentes são de registro e tempo. As sete etiquetas KCFI dos callbacks conferem. Nome, dependências, aliases e licença coincidem nos metadados. Apenas 3/22 funções coincidem em bytes e o runtime normalizado diverge. Duas compilações limpas produziram objetos idênticos.

O `vermagic` local difere do original. A saída do kernel não contém `Module.symvers`, o compilador difere e o BTF foi omitido sem `vmlinux`. Os CRCs foram comparados com a tabela de diagnóstico fornecida ao Kbuild. A origem do provedor de log IPC permanece inferida. USB, DSP, IOMMU, transporte QMI e concorrência reais permanecem sem teste. Nenhum módulo foi assinado ou instalado e o smartphone não foi acessado.

## English

**Candidate with counterparts for all 22 named stock functions.** It includes platform registration and removal, QMI tables, request dispatch, USB descriptors, ring and buffer preparation, and cleanup. Named coverage does not establish full equivalence. The candidate remains physically untested and was not installed.

ARM64 comparison passed 12,759 helper scenarios, 20 platform lifecycle scenarios, 62 QMI dispatch scenarios and 19 USB descriptor scenarios. All three QMI descriptors match recursively. Resource preparation matched exactly in 23/26 scenarios. Three cleanup differences were checked separately.

The candidate avoids freeing a null buffer, frees the scatterlist when mapping fails, and unmaps the buffer when interface information allocation fails. One candidate-only test checks rejection of a scatterlist acquisition error. The candidate also rejects invalid indices and permits cleanup without a created service. The decoded QMI request allocation is 48 bytes, the local structure size, while stock declares 46.

All 64 candidate import CRCs match stock, which has 67 imports. The three omitted imports concern logging and time. All seven callback KCFI tags match. Name, dependencies, aliases and license match in metadata. Only 3/22 functions match in raw bytes and normalized runtime differs. Two clean builds produced identical objects.

Local `vermagic` differs from stock. Kernel output lacks `Module.symvers`, the compiler differs, and BTF was skipped without `vmlinux`. CRCs were compared against the diagnostic symbol table supplied to Kbuild. IPC logging provider ownership remains inferred. Real USB, DSP, IOMMU, QMI transport and concurrency remain untested. No module was signed or installed and the phone was not accessed.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-snd-usb-audio-qmi-core/SOURCE.md) · [Funções auxiliares / Helpers](../validation/snd-usb-audio-qmi-core-offline-emulation.json) · [Plataforma / Platform](../validation/snd-usb-audio-qmi-core-offline-probe.json) · [Despacho / Dispatch](../validation/snd-usb-audio-qmi-core-offline-request.json) · [USB](../validation/snd-usb-audio-qmi-core-offline-usb-descriptors.json) · [Recursos / Resources](../validation/snd-usb-audio-qmi-core-offline-resources.json) · [Descritores QMI / QMI descriptors](../validation/snd-usb-audio-qmi-core-offline-descriptors.json) · [KCFI](../validation/snd-usb-audio-qmi-core-offline-kcfi.json) · [Metadados / Metadata](../validation/snd-usb-audio-qmi-core-offline-metadata.json) · [CRCs](../validation/snd-usb-audio-qmi-core-offline-versions.json) · [Funções / Functions](../validation/snd-usb-audio-qmi-core-offline-functions.json) · [Runtime](../validation/snd-usb-audio-qmi-core-offline-runtime.json) · [Resumo / Summary](../validation/snd-usb-audio-qmi-core-trial.json)

## Reprodução / Reproduction

Execute [build_snd_usb_audio_qmi_core_review.sh](../tools/build_snd_usb_audio_qmi_core_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e `TEST_PYTHON` definidos. O compilador Android LLVM deve estar no `PATH`. O Python de teste requer pyelftools e Unicorn. O diretório de saída deve ser novo. `QMI_PROVIDER` pode indicar o ELF de `qmi_helpers` quando ele não estiver ao lado de `STOCK`. São necessários `modinfo` e `modprobe`. / The script builds and compares local files only.

## Atualização contínua / Ongoing updates

Ao encontrar uma nova fonte, registre o endereço, revisão, licença, hash e caminho local. Indique se foi usada ou apenas consultada. Atualize o relatório, o README e o registro de validação quando houver novos resultados. / Record source URL, revision, license, hash and local path, and distinguish used and reviewed sources. Update the report, README and validation log with new results.


## 2026-12-30 · Compilação reproduzível e ensaio preparado / Reproducible build and prepared trial

A revisão acima descreve a etapa offline anterior. Duas novas compilações idênticas usaram Android Clang r536225 build 12833971. O módulo foi assinado localmente e as imagens passaram na pré-verificação. O aparelho foi consultado somente para leitura e continua com o módulo original. O runtime e o `vermagic` diferem. Consulte o [ensaio preparado](snd-usb-audio-qmi-device-trial.md), os [resultados reproduzíveis](../validation/snd-usb-audio-qmi-repro-versions.json) e a [pré-verificação](../validation/snd-usb-audio-qmi-image-preflight.json).

The review above describes the earlier offline stage. Two new identical builds used Android Clang r536225 build 12833971. The module was signed locally and the images passed preflight. The phone was read only and still runs the original module. Runtime and vermagic differ. See the [prepared trial](snd-usb-audio-qmi-device-trial.md), [reproducible results](../validation/snd-usb-audio-qmi-repro-versions.json) and [preflight](../validation/snd-usb-audio-qmi-image-preflight.json).


O [ensaio autorizado](snd-usb-audio-qmi-device-trial.md) confirmou boot, identidade e vínculo no NX809J. O áudio USB real permanece sem validação. / The authorized trial confirmed boot, identity and binding. Real USB audio remains unverified.
