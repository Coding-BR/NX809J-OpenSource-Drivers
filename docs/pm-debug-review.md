# pm_debug · Reconstrução parcial / Scoped reconstruction

## Português

**24/37 símbolos de função com implementação parcial compilada.** O objeto contém auxiliares de contagem, consulta de UID, leitura de cabeçalho de pacote, parâmetros, suspensão, consultas de modem e encaminhamento de filtros. Dez funções coincidem em bytes brutos antes das relocações. O objeto foi compilado duas vezes com o mesmo SHA-256.

A emulação ARM64 passou em 4.508 casos selecionados. Os serviços de tempo, socket, cópia de pacote, registro, IMEM e chamadas de outras rotinas foram simulados. O teste de contagem de pacotes é sequencial e não comprova comportamento concorrente. As funções de encaminhamento usam filtros simulados.

Ainda faltam os filtros IPv4 e IPv6, a coleta e o cálculo de estatísticas SMEM, o controle de registro de hooks, o parâmetro de tempo de tela, a inicialização de subsistemas e a entrada e saída do módulo. As rotinas externas usadas pelo objeto continuam sem implementação neste escopo. Nenhum módulo carregável foi produzido. Não há validação de ABI completa ou de hardware.

## English

**24/37 function symbols have scoped compiled implementations.** The object covers counter helpers, UID lookup, packet header access, parameters, suspend handling, modem queries and filter forwarding. Ten functions match raw bytes before relocations. Two clean builds produced the same object SHA-256.

ARM64 emulation passed 4,508 selected cases. Time, socket, packet copy, logging, IMEM and calls to other routines were mocked. Packet rate tests are sequential and do not establish concurrent behavior. Forwarding functions use mocked filters.

IPv4 and IPv6 filters, SMEM statistics collection and calculation, hook registration, the screen-time parameter, subsystem initialization and module entry and exit remain pending. External routines used by the object remain unimplemented in this scope. No loadable module was produced. Full ABI and hardware validation remain pending.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-pm-debug/SOURCE.md) · [Código / Code](../drivers/pm_debug/scoped/) · [Funções / Functions](../validation/pm-debug-offline-functions.json) · [Emulação / Emulation](../validation/pm-debug-offline-emulation.json) · [Reprodução / Reproducibility](../validation/pm-debug-reproducibility.json)

Execute [build_pm_debug_scoped.sh](../tools/build_pm_debug_scoped.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `STOCK` e `OUT` definidos. Use uma saída nova, LLVM Android no `PATH` e Python com pyelftools e Unicorn. O script compila somente um objeto e executa comparações locais. O smartphone não foi acessado. / Set those variables, use a new output directory, Android LLVM on `PATH`, and Python with pyelftools and Unicorn. The script builds only an object and runs local comparisons. The phone was not accessed.
