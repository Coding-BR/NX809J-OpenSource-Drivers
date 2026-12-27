# Pesquisa nas árvores públicas / Public kernel tree review

## Português

Foram consultadas as árvores completas de `drivers/` em duas revisões fixadas. O [índice](trees.json) registra os hashes Git e a ausência de truncamento. Foram examinados 20.216 e 19.538 arquivos C, respectivamente.

- [Crisp Xiaomi SM8750](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/tree/e3790eee85fb8ebee9df53b6fe198980b5a76467)
- [Peridot Xiaomi](https://github.com/Peridot-Development/kernel_xiaomi_peridot/tree/062233df735dd3db2e20aea2f7d3f87c0b1ffde2)

As [242 correspondências de nomes](name-matches.json) são pistas heurísticas. A busca usou o inventário anterior a esta rodada e normalizou nomes e prefixos QCOM, QTI e MSM. Uma árvore LineageOS também foi tentada, mas a consulta recursiva retornou HTTP 500 e ficou fora deste índice.

Foram feitas 64 [tentativas de compilação](trials.json) para entradas antes sem pista, com 20 builds exploratórios e 44 falhas. Os [ensaios adicionais](retries.json) registram ajustes de configuração e código. O resultado exploratório inicial continua preservado. Dez módulos receberam auditoria offline, incluindo um módulo de dados QMI. As fontes e os resultados individuais estão no [painel](../../inventory/reconstruction-status.md).

O regulador AMOLED foi limitado ao comportamento observado nas instruções originais para a seleção de mitigação de ruído. Essa alteração específica do aparelho requer teste físico futuro. A assinatura foi verificada localmente com certificados Coding-BR. Não foi verificada a confiança do kernel nesses certificados.

O procedimento usa o [Kbuild oficial](https://docs.kernel.org/kbuild/modules.html) e a [documentação de assinatura de módulos](https://docs.kernel.org/admin-guide/module-signing.html). A comparação de CRCs usa uma tabela diagnóstica. Os prefixos de release de `vermagic` diferem. Nenhum módulo desta rodada foi instalado ou carregado.

## English

The complete `drivers/` trees of two pinned revisions were queried. The [index](trees.json) records Git hashes and confirms that neither response was truncated. The trees contained 20,216 and 19,538 C files.

The [242 filename matches](name-matches.json) are heuristic leads. The search used the inventory from before this round and normalized names and QCOM, QTI and MSM prefixes. A LineageOS tree was also attempted, but its recursive request returned HTTP 500 and was excluded from the index.

There were 64 [exploratory builds](trials.json) for entries previously lacking a lead, with 20 successful builds and 44 failures. The [retries](retries.json) record configuration and source changes. The initial results remain preserved. Ten modules received an offline audit, including one QMI data module. Individual sources and results are linked from the [dashboard](../../inventory/reconstruction-status.md).

The AMOLED regulator's spur-mitigation decision was restricted to the behavior observed in the original instructions. This device-specific change needs future physical testing. Signatures were verified locally with Coding-BR certificates. Kernel trust in those certificates remains untested.

The procedure uses the official [Kbuild guide](https://docs.kernel.org/kbuild/modules.html) and [module signing guide](https://docs.kernel.org/admin-guide/module-signing.html). CRC comparisons use a diagnostic table. The `vermagic` release prefixes differ. No module from this round was installed or loaded.

## Reprodução / Reproduction

- `tools/find_public_tree_sources.py --inventory INVENTORY.csv --output NEW_DIRECTORY` queries the pinned trees. The archived matches retain the earlier inventory states.
- `tools/try_public_tree_sources.py --help` lists the local build inputs. Use the archived `name-matches.json` to reproduce the initial unmapped selection. The script requires the configured ARM64 kernel build, toolchain, diagnostic symbol table and original modules.
- `tools/build_vendor_offline.sh DRIVER` performs the stricter build and comparisons for documented candidates. It requires the environment variables shown at the start of the script and a new output directory.
