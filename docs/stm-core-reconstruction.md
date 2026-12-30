# stm_core · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Candidata offline, revisão de ABI pendente.** O módulo oferece a infraestrutura de rastreamento STM e a gestão de políticas. O build anterior falhava por incluir apenas `core.c`. A composição `core.o + policy.o` do kernel resolveu os símbolos ausentes. Os três arquivos de origem coincidem com a revisão pública Nubia fixada.

A candidata apresenta 47/54 funções idênticas em bytes brutos, 72/72 CRCs de importação e 9/9 de exportação. Os metadados coincidem. A comparação normalizada do módulo diverge. A compilação local inclui verificações KCFI em chamadas indiretas que não aparecem nas duas rotas comparadas do original. A proteção foi mantida.

Passaram 714 cenários ARM64 de escrita de pacotes e fontes, com callbacks e SRCU simulados. Dois testes adicionais confirmaram que a candidata interrompe chamadas com identificador de tipo incorreto. Duas compilações limpas produziram o mesmo SHA-256.

A configuração real de políticas, a remoção concorrente e o rastreamento físico seguem sem teste. O candidato está sem assinatura e não foi instalado. O BTF não foi gerado por falta de vmlinux. Nenhum dado foi gravado no aparelho.

## English

**Offline candidate with ABI review pending.** The module provides STM tracing and policy management. The earlier build failed because it included only `core.c`. The kernel's `core.o + policy.o` composition resolved the missing symbols. All three source files match the pinned public Nubia revision.

The candidate matches 47/54 raw functions, 72/72 import CRCs and 9/9 export CRCs. Metadata matches. Normalized module comparison differs. The local build adds KCFI checks to indirect calls absent from the two compared stock paths. The protection was retained.

714 ARM64 packet and source-write scenarios passed with mocked callbacks and SRCU. Two additional tests confirmed that the candidate traps on incorrect type IDs. Two clean builds produced the same SHA-256.

Real policy setup, concurrent unlink and physical tracing remain untested. The candidate is unsigned and was not installed. BTF was unavailable without vmlinux. Nothing was written to the device.

[Fontes / Sources](../references/nx809j-stm-core/SOURCE.md) · [Código / Code](../drivers/stm_core/) · [Revisão / Review](../validation/stm-core-offline-review.json) · [Funções / Functions](../validation/stm-core-offline-functions.json) · [Emulação / Emulation](../validation/stm-core-offline-arm64.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/stm_core.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_stm_core.sh
~~~

Requer Clang Android 19 r536225, compilação ARM64 preparada, pyelftools e Unicorn. / Requires Android Clang 19 r536225, prepared ARM64 build files, pyelftools and Unicorn.

## Revisão estrita adicional / Additional strict review

47/54 funções brutas coincidiram com CRCs de kernel gerados de fonte. O runtime normalizado continua divergente. As verificações KCFI foram mantidas. [Diagnóstico](../validation/stm-core-local-strict-attempt.json). Sem instalação. / No installation.

### Revisão adicional da fonte upstream

O `core.c` local coincide byte a byte com Linux estável v6.12.23.
As sete funções com diferenças no binário também têm texto idêntico nessa
revisão. Os 49 prefixos KCFI identificados nos dois módulos coincidem, mas
a instrumentação de chamadas indiretas ainda difere. O módulo permanece
parcial e a proteção foi mantida.
[Fontes consultadas e resultados](../validation/stm-core-upstream-source-review.json).

### Ciclo de vínculo emulado / Emulated link lifecycle

[54 cenários ARM64 adicionais](../validation/stm-core-link-arm64.json) compararam a leitura do vínculo e a remoção com o original. Foram verificados os caminhos de vínculo igual, diferente ou ausente, ordem dos callbacks, argumentos e estado da lista. Os serviços do kernel e a liberação da saída foram simulados. Concorrência real, políticas e hardware continuam sem validação.

[54 additional ARM64 scenarios](../validation/stm-core-link-arm64.json) compared link display and detach against stock. They checked matching, different and absent links, callback order and arguments, and list state. Kernel services and output release were mocked. Real concurrency, policies and hardware remain unverified.

[Teste / Test](../tools/test_stm_link_arm64.py) · [Layout / Layout](../tools/probe_stm_link_layout.c)
