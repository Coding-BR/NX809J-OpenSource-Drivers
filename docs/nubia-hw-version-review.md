# nubia_hw_version · Reconstrução parcial / Partial reconstruction

## Português

**Atualização atual.** O CRC RF foi recuperado e a candidata foi testada no aparelho. Veja o [ensaio no NX809J](nubia-hw-version-device-trial.md). As seções históricas abaixo registram a revisão anterior.

A candidata foi reconstruída a partir do módulo ARM64 original. As tabelas PCB e RF, a sequência de leitura GPIO, os estados de pinctrl e os atributos sysfs foram recuperados da análise ELF. A emulação detectou uma troca de linhas na tabela PCB, que foi corrigida.

**Resultado parcial.** Coincidem 25/25 CRCs de importação e 4/5 de exportação. O CRC de `nubia_get_rf_band_by_gpio` é `0x40f96b56` no original e `0x2b8e1c80` na candidata. Os nomes dos tipos foram inferidos por KCFI. A definição C completa permanece desconhecida. 13/20 funções coincidem em bytes e as seções de execução ainda divergem.

Passaram 8.545 cenários ARM64 com serviços simulados, incluindo 1.024 combinações de entradas GPIO, 168 cenários de probe/remoção e quatro de inicialização/saída. A comparação cobre resultados e chamadas selecionadas. Logs, concorrência, hardware e aceitação pelo kernel permanecem sem validação. As 19/19 etiquetas KCFI coincidem após ajustar os nomes dos dois tipos de estrutura. Nome, licença, dependências, alias e `vermagic` coincidem na compilação isolada. Duas compilações limpas geraram o mesmo SHA-256 sem assinatura. Nada foi instalado.

## English

**Current update.** The RF CRC matches and the candidate was tested on the device. See the [NX809J trial](nubia-hw-version-device-trial.md). The historical text below describes the earlier review.

The candidate was reconstructed from the stock ARM64 module. ELF analysis recovered the PCB and RF tables, GPIO read sequence, pinctrl states and sysfs attributes. Emulation exposed a swapped pair of PCB table rows, which was corrected.

**Partial result.** All 25 import CRCs and four of five export CRCs match. The RF helper CRC differs. Type names were inferred using KCFI, while the full original C definition remains unknown. 13/20 functions match in raw bytes and runtime sections still differ.

The 8,545 ARM64 scenarios passed with mocked services, including 1,024 GPIO input patterns, 168 probe/removal scenarios and four init/exit scenarios. Selected calls and results are compared. Logs, concurrency, hardware and kernel acceptance remain unverified. All 19/19 KCFI tags match after adjusting the two structure type names. Name, license, dependencies, aliases and `vermagic` match in the isolated build. Two clean unsigned builds produced the same SHA-256. Nothing was installed.

[Fontes / Sources](../references/nx809j-nubia-hw-version/SOURCE.md) · [Código / Code](../drivers/nubia_hw_version/) · [Resumo / Summary](../validation/nubia-hw-version-offline-review.json) · [KCFI](../validation/nubia-hw-version-review-kcfi.json) · [Emulação / Emulation](../validation/nubia-hw-version-review-emulation.json) · [CRCs](../validation/nubia-hw-version-review-versions.json) · [Funções / Functions](../validation/nubia-hw-version-review-functions.json) · [Seções / Sections](../validation/nubia-hw-version-review-runtime.json) · [Metadados completos / Full metadata](../validation/nubia-hw-version-review-module-metadata.json) · [Metadados / Metadata](../validation/nubia-hw-version-review-metadata.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/nubia_hw_version.ko OUT=/tmp/new-nubia-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_nubia_hw_version_review.sh
~~~

A emulação exige pyelftools e Unicorn. Use uma pasta de saída nova. A candidata não deve ser carregada. / Emulation requires pyelftools and Unicorn. Use a new output directory. Do not load the candidate.

A busca comparou assinaturas de tipo normalizadas pelo Clang. O ajuste dos nomes das estruturas recuperou as duas etiquetas divergentes, confirmadas no módulo compilado. Isso não identifica sozinho a definição completa nem o CRC de exportação. / The type search compared Clang-normalized signatures. The two previously differing tags now match in the compiled module. The full type definition and export CRC remain unresolved.

A função `nubia_get_gpio_status` foi examinada e não contém prefixo KCFI. A contagem exclui essa função. / `nubia_get_gpio_status` was examined and has no KCFI prefix. It is excluded from the count.

## Candidata preparada / Prepared candidate

O gerador local de versões trata definições em arquivos `.c` como privadas. A estrutura RF foi movida para um cabeçalho público. Os nomes dos membros e parâmetros e o tipo `uint32_t` foram inferidos de um artefato local anterior. O CRC gerado passou de `0x2b8e1c80` para `0x40f96b56`, igual ao original. Essa coincidência não prova a implementação integral. / The local version generator treats definitions in `.c` files as private. The public header and inferred member and parameter types produce the stock RF CRC. Matching CRCs do not establish full equivalence.

As duas compilações foram idênticas. Os 25 CRCs de importação, cinco de exportação e 19 etiquetas KCFI coincidem. Os 8.545 cenários simulados passaram. O runtime normalizado continua divergente. A assinatura CMS foi verificada localmente. A imagem preparada alterou somente o módulo alvo e preservou os metadados verificados e os demais descritores AVB. O backup corresponde ao par em uso no aparelho. Nenhuma partição foi gravada para esta candidata. GPIO físico, concorrência e aceitação pelo kernel permanecem pendentes. / Two builds matched. All listed CRCs, KCFI tags and simulated cases matched. The normalized runtime differs. The local signature and prepared images were verified, with the active pair backed up. No device partition was written for this candidate. Physical GPIO, concurrency and kernel acceptance remain unverified.

[Resumo](../validation/nubia-hw-version-next-summary.json) · [Diagnóstico RF](../validation/nubia-hw-version-rf-abi-diagnosis.json) · [Assinatura](../validation/nubia-hw-version-signed-trial.json) · [Imagens](../validation/nubia-hw-version-image-preflight.json) · [Certificado público](../certificates/coding-br-nubia-hw-version-trial.pem) · [Preparação](../tools/prepare_nubia_hw_version_trial_image.py)

O ensaio posterior confirmou boot, identidade e atributos da placa. / The subsequent trial confirmed boot, identity and board attributes. [Resultado](nubia-hw-version-device-trial.md)
