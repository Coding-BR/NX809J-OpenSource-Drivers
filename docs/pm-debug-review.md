# pm_debug · Candidato offline / Offline candidate

**Estado atual · [ativo em teste no NX809J](pm-debug-device-trial.md).** Boot, identidade e leitura de parâmetros confirmados. A equivalência funcional completa permanece sem comprovação.

## Ensaio preparado localmente · 30/12/2026

O telefone ainda carregava o original. Três compilações locais produziram o mesmo SHA-256. O provedor original `smem.ko`, conferido pelo hash do inventário, exporta `qcom_smem_get` com o CRC esperado. Os 28 CRCs de importação, dois de exportação, 15 parâmetros e 23 etiquetas KCFI coincidem. Os 18.382 cenários simulados passaram também no binário assinado.

O módulo foi assinado com o certificado de teste [Coding-BR](../certificates/coding-br-pm-debug-trial.pem). A assinatura CMS foi verificada e a remoção de dados de depuração preservou as seções de execução. O prefixo de versão difere do original. Os demais campos de `vermagic` coincidem e a versão candidata corresponde ao kernel alvo. O build usa uma tabela diagnóstica, sem `Module.symvers` completo ou BTF. A aceitação pelo kernel permanece sem teste.

As imagens locais foram reconstruídas duas vezes com bytes idênticos. A comparação preservou os metadados de 319 caminhos e 23 descritores AVB. Somente `pm_debug.ko` foi substituído na árvore extraída. O par anterior, com Wi-Fi v10, está preservado em `.build/pm-debug-prepared/recovery/`. As imagens de teste ficam em `.build/pm-debug-prepared/test/`. Não houve gravação no telefone.

[Binário e testes](../validation/pm-debug-signed-trial.json) · [Pré-verificação das imagens](../validation/pm-debug-image-preflight.json) · [Conferência anterior](../validation/next-driver-readiness-20261230.json)

Os scripts de gravação e restauração verificam slot, TWRP, tamanhos, montagens e hashes. Ainda não foram executados no aparelho. Qualquer gravação exige autorização específica. Em caso de falha de boot, a recuperação pode exigir acesso físico ao TWRP.

## Português

O código local implementa os 37 símbolos de função identificados no módulo original. O Kbuild vinculou um `pm_debug.ko` candidato sem assinatura. O código inclui os filtros IPv4 e IPv6, a coleta SMEM, os cálculos de retomada, os parâmetros e o ciclo de vida do módulo.

As comparações locais registraram 14/37 nomes com bytes brutos idênticos antes das relocações, 28/28 CRCs de importação, 2/2 CRCs de exportação, 15/15 parâmetros e 23/23 entradas KCFI verificadas. A emulação ARM64 passou em 18.382 cenários com serviços do kernel simulados. Duas compilações em diretórios distintos produziram o mesmo SHA-256.

O nome de versão do kernel foi configurado em uma saída isolada para coincidir com o `vermagic` original. Os CRCs de importação vieram da tabela diagnóstica e foram conferidos contra o módulo original. A associação de `qcom_smem_get` ao provedor `smem` foi inferida da dependência original e ainda requer conferência com o binário do provedor. O BTF foi omitido pelo Kbuild devido à ausência de `vmlinux`. O compilador local também difere daquele usado no kernel original.

O candidato permanece em revisão de ABI. A emulação usa estados selecionados e chamadas simuladas. Concorrência, integração com o kernel, assinatura e comportamento no hardware continuam sem validação. Nenhum módulo foi assinado, instalado ou carregado. O smartphone não foi acessado.

## English

The local source implements the 37 function symbols identified in the original module. Kbuild linked an unsigned `pm_debug.ko` candidate. The source covers IPv4 and IPv6 filtering, SMEM collection, resume calculations, parameters and the module lifecycle.

Local comparisons recorded 14/37 names with identical raw bytes before relocation, 28/28 import CRCs, 2/2 export CRCs, 15/15 parameters and 23/23 checked KCFI entry points. ARM64 emulation passed 18,382 scenarios with mocked kernel services. Two builds in separate directories produced the same SHA-256.

The kernel release string was configured in an isolated build output to match the original `vermagic`. Import CRCs came from the diagnostic table and were checked against the original module. Ownership of `qcom_smem_get` by `smem` was inferred from the original dependency and still needs verification against the provider binary. Kbuild skipped BTF because `vmlinux` was unavailable. The local compiler also differs from the original kernel compiler.

The candidate remains under ABI review. Emulation covers selected states and mocked calls. Concurrency, kernel integration, signing and hardware behavior remain unverified. No module was signed, installed or loaded. The smartphone was not accessed.

## Evidências / Evidence

[Fontes](../references/nx809j-pm-debug/SOURCE.md) · [Código](../drivers/pm_debug/) · [Funções](../validation/pm-debug-offline-functions.json) · [Emulação](../validation/pm-debug-offline-emulation.json) · [CRCs](../validation/pm-debug-offline-versions.json) · [Parâmetros](../validation/pm-debug-offline-params.json) · [KCFI](../validation/pm-debug-offline-kcfi.json) · [Metadados](../validation/pm-debug-offline-metadata.json) · [Reprodução](../validation/pm-debug-reproducibility.json)

## Reprodução / Reproduction

Execute [build_pm_debug_module.sh](../tools/build_pm_debug_module.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `STOCK`, `SYMVERS` e `OUT` definidos. Use uma saída nova sem espaços, LLVM Android no `PATH` e Python com pyelftools e Unicorn. `TEST_PYTHON` seleciona o interpretador. `SMEM` permite conferir o CRC diretamente quando o módulo provedor estiver disponível.

O `KERNEL_OUT` usado foi uma cópia isolada dos cabeçalhos preparados, com `CONFIG_LOCALVERSION_AUTO` desativado e `CONFIG_LOCALVERSION="-maybe-dirty-4k"`. A tabela `SYMVERS` foi a tabela diagnóstica local com CRCs extraídos dos módulos originais. O script compila e compara arquivos locais.

Run the linked script with a fresh output directory and the variables above. The isolated kernel output used the matching release configuration. The diagnostic symbol table supplies CRCs extracted from original modules. The script builds and compares local files only.
