# qpace_drv · Revisão offline / Offline review

## Português

**Revisão offline histórica.** A situação atual está no [ensaio no aparelho](qpace-drv-device-trial.md). O QPaCE é o acelerador Qualcomm de compressão de páginas e cópia por hardware. A base pública do OnePlus contém a interface de filas correspondente ao módulo do NX809J. Foram encontrados os 22/22 nomes de funções do original. Vinte funções coincidem em bytes brutos. As duas operações urgentes diferem em bytes e foram comparadas por emulação.

A candidata remove a instrumentação adicional de trace da base e reproduz a segunda tentativa de operação urgente com quatro escritas de 32 bits observadas no ELF. Foram comparados 720 casos de filas e disparo, 160 de consumo de eventos, 912 de operações urgentes, 48 de espera, 4 de inicialização de anéis, 8 de interrupção e 4 de disponibilidade. Os campos e efeitos simulados coincidiram. A emulação usa memória, callbacks, serviços do kernel e registradores simulados.

Os 44 CRCs de importação e 10 de exportação coincidem com o original. Nome, licença e dependências coincidem. O `vermagic` difere. A comparação normalizada do objeto permanece divergente. Duas compilações limpas produziram o mesmo SHA-256 `f79bdda655581d82fb5a0c2945f7d8f8558e025165f00f7631e99b6587a4dc3e`.

A sondagem completa da plataforma, a inicialização real, a energia, o interconnect, DMA, interrupções reais, concorrência e a integração com zram permanecem sem validação. O compilador difere daquele usado no kernel local e o BTF foi omitido sem `vmlinux`. Nesta etapa histórica, nenhum módulo foi assinado, instalado ou carregado. O smartphone não foi acessado.

## English

**Historical offline review.** See the [device trial](qpace-drv-device-trial.md) for current status. QPaCE is Qualcomm's hardware page compression and copy accelerator. The public OnePlus base contains the queue interface corresponding to the NX809J module. All 22 stock function names were found. Twenty functions match in raw bytes. The two urgent operations differ in bytes and were compared through emulation.

The candidate removes additional trace instrumentation and reproduces the second urgent attempt using four 32-bit writes observed in the ELF. Comparisons matched in 720 queue and trigger cases, 160 event consumption cases, 912 urgent cases, 48 wait cases, 4 ring initialization cases, 8 interrupt cases and 4 availability cases. The emulator uses simulated memory, callbacks, kernel services and registers.

All 44 import and 10 export CRCs match stock. Name, license and dependencies match. `vermagic` differs. Normalized object comparison still differs. Two clean builds produced the same SHA-256 `f79bdda655581d82fb5a0c2945f7d8f8558e025165f00f7631e99b6587a4dc3e`.

Full platform probing, real initialization, power, interconnect, DMA, physical interrupts, concurrency and zram integration remain unverified. The compiler differs from the one used for the local kernel and BTF was skipped without `vmlinux`. At this historical stage no module was signed, installed or loaded. The phone was not accessed.

## Evidências / Evidence

[Fontes / Sources](../references/oneplus-sm8845-qpace/SOURCE.md) · [Código / Code](../drivers/qpace-drv/) · [Emulação / Emulation](../validation/qpace-drv-offline-emulation.json) · [CRCs](../validation/qpace-drv-offline-versions.json) · [Funções / Functions](../validation/qpace-drv-offline-functions.json) · [Metadados / Metadata](../validation/qpace-drv-offline-metadata.json) · [Runtime](../validation/qpace-drv-offline-runtime.json) · [Resumo / Summary](../validation/qpace-drv-trial.json)

## Reprodução / Reproduction

Execute [build_qpace_review.sh](../tools/build_qpace_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e opcionalmente `TEST_PYTHON` definidos. O LLVM Android deve estar no `PATH`. O Python requer pyelftools e Unicorn. O diretório de saída deve ser novo. / The script builds and compares local files only. The diagnostic symbol table supplies CRCs and excludes the stock module's exports before building.

## Nova compilação / New build

Após o ensaio de `gpio_keys_nubia`, o QPaCE foi recompilado duas vezes com a configuração local do kernel alvo. As duas saídas idênticas têm SHA-256 `96103ef4fe24e8964b9883c46a2e907d7389abddd7d23c7085e3e1633ec39bba`. O hash difere da compilação histórica acima. Os 44 CRCs de importação, 10 de exportação e 1.856 cenários simulados coincidiram. O prefixo de versão do vermagic difere do original e corresponde à compilação local. O runtime normalizado continua divergente. Naquela revisão nenhuma assinatura ou instalação foi feita para QPaCE.

After the GPIO trial, two builds with the local target kernel configuration produced the same hash shown above. It differs from the historical build. The 44 import CRCs, 10 export CRCs and 1,856 simulated cases matched. The vermagic release prefix differs from stock and matches the local build. Normalized runtime still differs. QPaCE was unsigned and uninstalled at that stage.

[Resumo](../validation/qpace-drv-next-summary.json) · [CRCs](../validation/qpace-drv-next-versions.json) · [Funções](../validation/qpace-drv-next-functions.json) · [Runtime](../validation/qpace-drv-next-runtime.json) · [Metadados](../validation/qpace-drv-next-metadata.json) · [Emulação](../validation/qpace-drv-next-emulation.json)

## Ensaio físico posterior / Subsequent device trial

A candidata foi assinada com certificado local Coding-BR e instalada no NX809J. O boot, o Build ID, os hashes e o vínculo de plataforma foram confirmados. O zram está ativo. O caminho físico de compressão e cópia continua sem comprovação. O runtime normalizado e o prefixo de versão do `vermagic` diferem do original. / The locally signed candidate was installed. Boot, identity and platform binding passed. The physical data path remains unverified.

[Ensaio e limites / Trial and limits](qpace-drv-device-trial.md) · [Assinatura](../validation/qpace-drv-signed-trial.json) · [Plataforma simulada](../validation/qpace-drv-signed-test_qpace_platform.json)

## Reprodução adicional / Additional reproduction

O script atualizado foi executado novamente com Android Clang 19.0.1, r536225, build 12833971. O módulo sem assinatura coincidiu byte a byte com a compilação usada no ensaio. Outra distribuição do Clang 19.0.1, build 12414805, alterou o hash e o Build ID. Use a versão indicada para reproduzir o hash. / The updated script produced a byte-identical unsigned module with build 12833971. A different Clang build changed the hash and Build ID.

[Resultado de reprodução / Reproduction result](../validation/qpace-drv-reproducibility.json)

## Revisão adicional de fontes / Additional source review

Foram revisadas 36 revisões públicas de `qpace.c` no repositório OnePlus. Os links e hashes estão no [registro de revisão](../references/nx809j-qpace-drv-partial-provider/reviewed-history-20261231.json). A revisão mais próxima na comparação textual foi [aa72d73a](https://github.com/LineageOS/android_kernel_oneplus_sm8850/blob/aa72d73ae4a743b4076e32d615325c3f04b55bc2/drivers/soc/qcom/qpace/qpace.c). A fonte local mantém a ordenação de escrita DMA e a tentativa adicional existentes na candidata. Nenhuma dessas revisões foi incorporada nesta rodada. A equivalência completa permanece pendente.

36 public OnePlus `qpace.c` revisions were reviewed. The review record contains links and hashes. The local candidate retains its DMA write ordering and additional retry. No reviewed revision was incorporated in this round. Full equivalence remains pending.

## Revisão de ordenação / Ordering review

[A comparação das rotinas urgentes](qpace-urgent-ordering-review.md) registra três variantes offline e os limites da simulação. / The review records three offline variants and simulation limits.
