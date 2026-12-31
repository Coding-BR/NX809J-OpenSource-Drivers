# mdt_loader · revisão offline / offline review

## Português

O carregador de firmware MDT é uma dependência de `msm-eva`. A [candidata de diagnóstico](../references/nx809j-msm-eva-source-abi/mdt-loader-diagnostic.patch) parte do código do kernel disponível e incorpora uma hipótese sobre o caminho de erro de `qcom_mdt_pas_init`, baseada nas instruções do módulo original.

A compilação usa 16 CRCs gerados de objetos do kernel e quatro exportações do provedor SCM compilado de fonte. As 20 versões importadas coincidem com as do original. Quatro das cinco exportações e quatro dos sete corpos de função em bytes brutos coincidem. A marca KCFI de `qcom_mdt_pas_init` coincide, mas seu CRC de exportação permanece diferente, `0xbdfd5937` no original e `0xc91cb184` na candidata.

Os caminhos de erro, a leitura de metadados e outras partes do runtime ainda divergem. A checagem de limites dos cabeçalhos ELF foi acrescentada após comparar as instruções. Quinze sondas de tipo compiladas não resolveram o CRC e duas variantes falharam na compilação. A interpretação do último argumento e da política de recuperação é experimental. A candidata inclui um caminho de panic observado na análise do binário e **não deve ser carregada**. A equivalência funcional e o comportamento do firmware não foram comprovados. Nenhum módulo foi instalado ou assinado.

O [levantamento de fontes](../validation/mdt-loader-20261231/source-survey.json) registra versões públicas do Android Common e Linux e seus hashes. As dez versões consultadas não contêm os caminhos `strstr` ou `panic` encontrados no original. As referências de branches podem mudar. Os hashes identificam os arquivos consultados.

## English

The MDT firmware loader is an `msm-eva` dependency. The [diagnostic candidate](../references/nx809j-msm-eva-source-abi/mdt-loader-diagnostic.patch) starts from the available kernel source and adds an inferred `qcom_mdt_pas_init` error path based on stock instructions.

The build uses 16 CRCs generated from kernel objects and four exports from the source-built SCM provider. All 20 import versions match stock. Four of five exports and four of seven raw function bodies match. The `qcom_mdt_pas_init` KCFI tag matches, but its export CRC differs, `0xbdfd5937` in stock and `0xc91cb184` in the candidate.

Error paths, metadata reading and other runtime sections still differ. A bounds check for ELF headers was added after comparing instructions. Fifteen compiled type probes did not resolve the CRC and two variants failed to compile. The last argument and recovery policy are inferred. The candidate contains a panic path observed in the binary and **must not be loaded**. Functional equivalence and firmware behavior remain unverified. No module was installed or signed.

The [source survey](../validation/mdt-loader-20261231/source-survey.json) records Android Common and Linux versions and their hashes. None of the ten examined versions contains the `strstr` or `panic` paths found in stock. Branch URLs may change. Hashes identify the files examined.

## Evidências e reprodução / Evidence and reproduction

Consulte os [relatórios](../validation/mdt-loader-20261231/) e o [plano de CRCs](../references/nx809j-msm-eva-source-abi/mdt-loader-kernel-crc-plan.json). See the [SCM source review](frpc-adsprpc-offline-review.md) for the provider. Use an isolated kernel build, ARM64 Clang, Python with pyelftools, modprobe and patch. The output directory must be new and have no spaces or parentheses.

~~~sh
python3 tools/build_kernel_import_crcs.py \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/mdt_loader.ko" \
  --plan references/nx809j-msm-eva-source-abi/mdt-loader-kernel-crc-plan.json \
  --output "$NEW_DIR/mdt-kernel-crcs.json"

python3 tools/build_mdt_loader_chain.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --kernel-crcs "$NEW_DIR/mdt-kernel-crcs.symvers" \
  --scm "$SCM_BUILD/qcom-scm.ko" --scm-report validation/fastrpc-adsprpc-source-20261231/scm-chain.json \
  --output "$NEW_DIR/mdt-loader"
~~~
