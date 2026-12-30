# Revisão de fontes NX809J públicas / Public NX809J source review

A árvore [Coding-BR](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036) contém fontes sob `vendor/qcom/opensource/zte-drivers`. Os arquivos se identificam como reconstruções. A origem como código oficial do fabricante permanece sem confirmação. A revisão fixada, caminhos e hashes estão no [relatório](../validation/nubia-public-review/report.json).

Foram compilados seis objetos ARM64 com a mesma configuração e comparados aos originais. A tabela mostra coincidências brutas de funções com chamadas externas diretas iguais.

| Driver | Candidata local | Fonte pública |
|---|---:|---:|
| IMEM | 2 | 3 |
| LED | 12 | 4 |
| Misc | 9 | 3 |
| Power supply | 28 | 3 |
| Sensor sensitivity | 1 | 0 |
| Stats info | 5 | 1 |

A função adicional do IMEM altera o comportamento de falha de inicialização. O LED apresenta uma rotina de inicialização de firmware com corpo coincidente. A candidata local inicializa trabalhos antes de expor interfaces e interrompe produtores na remoção. A ordem precisa ser preservada antes de incorporar o trecho. Em Misc, a busca coincidente da fonte pública não usa o mutex da candidata local. A proteção foi mantida. Os demais módulos não apresentaram funções brutas exclusivas da fonte pública.

The [public tree](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036) describes these files as reconstructions. Manufacturer provenance is unverified. Six ARM64 objects were compiled under the same prepared configuration. The table reports raw function matches with matching direct external calls. The public IMEM initializer differs in failure handling. LED has one additional matching firmware initializer, whose ordering requires review because the local candidate prepares work before exposing interfaces. The public Misc lookup lacks the local mutex. These changes were not adopted. No modules were installed.

Use `tools/compare_ledtrig_functions.py` on each stock module and compiled object for the detailed comparison. The report records shared function counts and matches after internal-call normalization as well.

Para repetir a comparação, use um checkout local contendo a revisão fixada e a compilação do kernel preparada. / To reproduce, use a local checkout containing the pinned revision and the prepared kernel build.

~~~sh
"$TEST_PYTHON" tools/review_nubia_zte_sources.py \
  --checkout /path/public-checkout --kernel-source "$KERNEL_SOURCE" \
  --kernel-out "$KERNEL_OUT" --stock-dir "$VENDOR_DLKM" \
  --output /path/new-review
~~~
