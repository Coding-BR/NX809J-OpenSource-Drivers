# boot_stats reconstruction

[Português](#português) · [English](#english)

## Português

### Estado

O candidato local `coding-br-boot-stats-1` foi compilado para ARM64 e assinado com um certificado Coding-BR. Os nove CRCs importados coincidem com os do módulo original extraído do aparelho. O candidato passou nos testes locais e na comparação de execução ARM64 simulada. **Boot e identidade foram confirmados no NX809J.** A precisão dos KPIs físicos continua pendente. [Resultado físico](boot-stats-device-trial.md).

O driver lê contadores de boot em duas regiões descritas na árvore de dispositivos e imprime mensagens KPI no log do kernel. A reconstrução usa `of_iomap`, `readl_relaxed` e libera os mapeamentos depois da leitura. O contador de carregamento é calculado como a diferença entre os campos de carga e exibição, em aritmética de 32 bits sem sinal.

### Evidências e limites

- [Fonte reconstruída](../drivers/boot_stats/boot_stats.c) e [referência Qualcomm com origem e licença](../references/qcom-boot-stats/SOURCE.md).
- Original extraído do aparelho com SHA-256 `6dbb66a250d8458b22f03f21003d7fad61478f471b94a19fa4f07f2ecbd881f9`.
- A referência pública antiga imprime métricas diferentes. A ordem dos campos e a subtração foram verificadas na desmontagem do binário original e na simulação ARM64.
- O aparelho informou os nós `qcom,msm-imem-boot_stats` e `qcom,mpm2-sleep-counter`, com frequência `32768` Hz no segundo nó. A leitura foi feita pela árvore de dispositivos, sem acesso direto à memória física.
- O teste C cobre oito cenários, incluindo falhas de busca, mapeamento, frequência, endereço e retorno modular de 32 bits. A emulação dos binários original e candidato compara retorno, mensagens e leituras MMIO em oito cenários. [Resultados ARM64](../validation/boot-stats-arm64.json).
- O candidato libera o mapeamento inicial também nas falhas posteriores. Essa limpeza melhora o caminho de erro e difere do original. A comparação não exige a mesma ordem de liberação dos mapeamentos.
- O `vermagic` do candidato usa o release observado no aparelho, enquanto o original contém `6.12.23-maybe-dirty-4k`. A árvore preparada e o compilador não são idênticos aos usados pelo fabricante. O build avisou sobre o `Module.symvers` completo ausente e a falta de `vmlinux` para BTF. Os CRCs vêm de entradas de diagnóstico do projeto.
- A assinatura PKCS#7 foi verificada localmente com o [certificado público](../certificates/coding-br-boot-stats.pem). O kernel do aparelho pode rejeitar a assinatura por falta de confiança na chave. O [ensaio físico](boot-stats-device-trial.md) confirmou carregamento e boot. A equivalência total em hardware permanece sem comprovação.

### Reprodução local

Use uma árvore de kernel preparada para o projeto, os símbolos de diagnóstico e o original extraído de uma fonte autorizada. O script exige um diretório de saída novo. O Python de teste precisa de `unicorn` e `pyelftools`.

~~~sh
KERNEL_SOURCE=/caminho/kernel \
KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/kernel-corrected.symvers \
STOCK=/caminho/boot_stats.ko \
OUT=/caminho/saida-nova \
TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_boot_stats.sh
~~~

O script compila e testa somente no computador. A chave privada fica fora do repositório. Uma instalação futura exige avaliação do procedimento de recuperação e autorização específica para as partições envolvidas.

## English

The local ARM64 candidate `coding-br-boot-stats-1` is signed with a Coding-BR certificate. All nine imported symbol versions match the extracted stock module. Eight host scenarios and eight simulated ARM64 comparisons passed. **Boot and identity were verified on the NX809J.** Physical KPI accuracy remains unverified. See the [physical trial](boot-stats-device-trial.md#english).

The driver reads boot counters from two device-tree regions and logs KPI values. The stock binary reports the unsigned difference between the kernel-load and display counters. The reconstruction also releases the initial mapping on subsequent failures. The older [public reference](../references/qcom-boot-stats/SOURCE.md) differs in its reported metrics.

The device tree exposed both compatible nodes and a 32768 Hz counter frequency. The diagnostic build uses the observed device release, which differs from the stock vermagic. The build lacks a complete kernel Module.symvers and vmlinux for BTF. The compiler also differs from the vendor compiler. The local PKCS#7 signature was verified using the [public certificate](../certificates/coding-br-boot-stats.pem). Boot and loaded identity were verified in the [physical trial](boot-stats-device-trial.md#english). Full hardware equivalence and physical KPI accuracy remain unverified.

Run the local reproduction command above with a prepared kernel tree, diagnostic symbols, stock module and a fresh output directory. The test Python needs unicorn and pyelftools. The script never accesses the device. Installing a candidate requires specific authorization for any partition writes and a recovery plan.
