# minidump — investigação parcial / Partial investigation

A [candidata de diagnóstico](../candidates/partial/minidump) reúne quatro unidades C e os cabeçalhos necessários. O [manifesto](../references/nx809j-partial-candidates/minidump.json) fixa a origem e o SHA-256 de cada arquivo. A maior parte vem de OnePlusOSS SM8850. `minidump_log.c` vem de uma revisão histórica LineageOS.

A compilação reproduz 74/77 funções em bytes brutos. Permanecem diferenças em `md_dump_process`, `md_module_process` e `msm_minidump_log_init`. A comparação normalizada de seções e relocações falhou. A opção `CONFIG_QCOM_DEBUG_SYMBOL` foi necessária para reproduzir chamadas ao provedor de símbolos.

O [relatório](../validation/boot-minidump-diagnostic-candidate.json) usa CRCs copiados do módulo original como valores provisórios para permitir a comparação de código. A origem dos CRCs e a propriedade dos provedores seguem sem validação. As dependências declaradas do original são `debug_symbol`, `qcom_dma_heaps` e `smem`. O diagnóstico não é uma candidata pronta para instalação.

## Reprodução local

Defina `KERNEL_SOURCE`, `KERNEL_OUT`, `TEST_PYTHON`, `STOCK` e `OUT` conforme o ambiente de compilação offline. `OUT` deve ser um diretório novo. Execute `bash tools/build_partial_minidump.sh`. O script só compila e compara arquivos locais.

## English

The partial diagnostic reproduces 74/77 raw function bodies. The three functions listed above and normalized runtime sections still differ. Source URLs and hashes are pinned per file. Stock CRCs are used solely as diagnostic placeholders, so provider ownership and ABI compatibility remain unverified. The unsigned candidate has not been installed or loaded. The script performs local builds and comparisons only.
