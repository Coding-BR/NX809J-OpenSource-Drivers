# ftmmod · Reconstrução parcial / Partial reconstruction

## Português

A candidata recupera o registro da plataforma, o grupo sysfs `zte_ftm` e os caminhos de consulta de estado. O acesso ao firmware e os endereços mapeados foram inferidos do módulo original. Consulte a [procedência](../references/nx809j-ftmmod/SOURCE.md).

**Resultado parcial.** Os 16/16 CRCs importados coincidem. Os metadados selecionados, incluindo as dependências `kmparam,qcom-scm`, coincidem. O identificador da versão do kernel difere. Seis de nove funções coincidem em bytes e as seções de execução divergem.

Em 768 cenários ARM64 simulados, os resultados observados coincidiram. Os testes cobrem falhas de registro e mapeamento, atributos sysfs, respostas simuladas do firmware e valores de entrada. Duas compilações limpas produziram o mesmo SHA-256. A revisão do provedor SCM revelou que ele escreve até o deslocamento 0x6f. O buffer anterior era curto e a simulação acionou a verificação de canário. O buffer agora tem 0x70 bytes. Passaram 768 comparações de diagnósticos e 9/9 etiquetas KCFI. Firmware real, memória física, concorrência e aceitação pelo kernel permanecem sem validação. Nada foi assinado ou instalado.

## English

The candidate recovers platform registration, the `zte_ftm` sysfs group and status queries. Firmware interfaces and mapped addresses are inferred from the original module.

**Partial result.** All 16 import CRCs match. Selected metadata, including `kmparam,qcom-scm` dependencies, matches. The kernel release string differs. Six of nine functions match in raw bytes and runtime sections differ.

Observed results matched in 768 simulated ARM64 scenarios. The tests cover registration and mapping failures, sysfs attributes, mocked firmware responses and input values. Two clean builds produced the same SHA-256. Provider disassembly showed writes through offset 0x6f. The previous buffer was too short and triggered a canary failure in simulation. The buffer now spans 0x70 bytes. All 768 diagnostic comparisons and 9/9 KCFI tags match. Real firmware, physical memory, concurrency and kernel acceptance remain unverified. Nothing was signed or installed.

[Code](../drivers/ftmmod/) · [Summary](../validation/ftmmod-offline-review.json) · [KCFI](../validation/ftmmod-review-kcfi.json) · [Diagnostics](../validation/ftmmod-review-logs.json) · [Emulation](../validation/ftmmod-review-emulation.json) · [CRCs](../validation/ftmmod-review-versions.json) · [Functions](../validation/ftmmod-review-functions.json) · [Sections](../validation/ftmmod-review-runtime.json) · [Metadata](../validation/ftmmod-review-metadata.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/ftmmod.ko PROVIDER_DIR=/path/full_vendor_boot OUT=/tmp/new-ftm-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_ftmmod_review.sh
~~~

A emulação exige pyelftools e Unicorn. O diretório de provedores deve conter os dois módulos originais com os hashes registrados. Não carregue a candidata. / Emulation requires pyelftools and Unicorn. The provider directory must contain the two stock modules with the recorded hashes. Do not load the candidate.
