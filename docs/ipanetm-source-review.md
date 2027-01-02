# ipanetm · revisão de fontes / Source review

## Português

**Diagnóstico parcial de objetos.** Três revisões públicas de `dataipa` foram compiladas para ARM64 com os mesmos cabeçalhos de diagnóstico do kernel OnePlus SM8650. Cada objeto foi compilado duas vezes no mesmo diretório e os bytes coincidiram. Nenhum módulo foi ligado, assinado ou instalado.

A versão SM8650 e a SM8750 reproduzem os tamanhos das duas funções do original, 404 bytes em `init_module` e 128 em `cleanup_module`, e as relocações normalizadas. Restam oito palavras de instrução diferentes. Elas carregam deslocamentos dos campos de log de `ipa3_context`. O original usa `0x8568` e `0x8570`, a compilação SM8650 usa `0x87c8` e `0x87d0`, e a SM8750 usa `0x8540` e `0x8548`. A estrutura do provedor `ipam` precisa ser conferida antes de vincular esses objetos. A revisão Redwood inclui chamadas NCM adicionais e difere também no fluxo de inicialização.

O código público de `ipam` foi localizado no diretório `dataipa`, com a lista de objetos em `ipa/Kbuild`. A reconstrução desse provedor e sua ABI seguem pendentes. Uma revisão SM8550 também foi consultada. Sua compilação diagnóstica parou por cabeçalhos ausentes na árvore publicada. Os valores de estrutura não foram alterados para forçar correspondência.

[Fontes, revisões e hashes](../references/nx809j-ipanetm-source-review/sources.json) · [Resumo](../validation/ipanetm-source-review/report.json) · [SM8650](../validation/ipanetm-source-review/oneplus-functions.json) · [SM8750](../validation/ipanetm-source-review/sm8750-functions.json) · [Redwood](../validation/ipanetm-source-review/redwood-functions.json)

## English

**Partial object diagnostic.** Three public `dataipa` revisions were compiled for ARM64 using the same OnePlus SM8650 diagnostic kernel headers. Each object was built twice in the same directory with identical bytes. No module was linked, signed or installed.

The SM8650 and SM8750 versions match the two stock function sizes, 404 bytes for `init_module` and 128 for `cleanup_module`, and normalized relocations. Eight instruction words differ. They load offsets of the `ipa3_context` log fields. Stock uses `0x8568` and `0x8570`, SM8650 uses `0x87c8` and `0x87d0`, and SM8750 uses `0x8540` and `0x8548`. The `ipam` provider structure still needs checking before linking. Redwood adds NCM calls and differs in initialization flow.

Public `ipam` source was located in `dataipa`, with its object list in `ipa/Kbuild`. Provider reconstruction and ABI remain open. An SM8550 revision was also reviewed. Its diagnostic build stopped on missing headers in the published tree. Structure offsets were left unchanged.

## Reprodução / Reproduction

Use the repositories and exact revisions in the source manifest. Set `ONEPLUS_REPO`, `SM8750_REPO` and `REDWOOD_REPO` to their checked-out roots. Set `KERNEL_SOURCE`, `KERNEL_OUT`, `STOCK` (the original `ipanetm.ko`), `TEST_PYTHON` and a new `OUT`. With Android Clang r536225 and the prepared ARM64 kernel build tools on `PATH`, run

~~~sh
bash tools/build_ipanetm_source_review.sh
~~~

O script verifica os hashes das fontes, cria uma cópia privada da saída do kernel e compara os objetos. / The script verifies source hashes, creates a private kernel output copy and compares objects.
