# msm_hw_fence · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Candidata parcial compilada offline.** O driver gerencia a sincronização de fences de hardware e a integração com Synx e Gunyah. A fonte do fabricante foi compilada para ARM64 e assinada localmente com um certificado Coding-BR de teste. O certificado não é uma chave aceita pelo aparelho.

- 161 de 217 funções do original têm bytes idênticos na comparação bruta. O candidato contém 216 funções. A comparação normalizada das seções e relocações ainda diverge.
- Os 108 CRCs importados coincidem. Dos 22 CRCs exportados, 17 coincidem. Os cinco CRCs divergentes pertencem a funções Synx e exigem revisão da ABI.
- As dependências declaradas coincidem como conjunto. Os provedores Gunyah e SCM foram atribuídos a partir dos nomes de dependência do original e precisam de confirmação independente.
- A compilação foi repetida em uma pasta limpa e reproduziu a comparação de funções e versões. A assinatura CMS local foi verificada.
- A configuração que habilita `rproc_set_state` não compilou com o kernel disponível. A tentativa de usar a função de memória de CPU Gunyah acrescentou uma importação ausente no original. Essas opções seguem pendentes de revisão.
- Não houve instalação, gravação ou teste físico. O BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel permanece sem comprovação.

[Fontes](../references/nx809j-msm-hw-fence/SOURCE.md) · [Código](../drivers/msm-hw-fence/) · [Resultado](../validation/msm-hw-fence-partial-trial.json) · [Funções](../validation/msm-hw-fence-partial-functions.json) · [CRCs](../validation/msm-hw-fence-partial-versions.json) · [Seções](../validation/msm-hw-fence-partial-runtime.json) · [Certificado](../certificates/coding-br-msm-hw-fence-partial.pem)

## English

**Partial offline candidate compiled.** This driver manages hardware fence synchronization and integrates with Synx and Gunyah. The vendor source was built for ARM64 and signed locally with a Coding-BR test certificate. This certificate is not a device-trusted key.

- 161 of 217 stock functions have identical raw bytes. The candidate contains 216 functions. Normalized sections and relocations still differ.
- All 108 import CRCs match. 17 of 22 export CRCs match. The five differing Synx CRCs require ABI review.
- Declared dependencies match as a set. Gunyah and SCM provider ownership was inferred from stock dependency names and requires independent confirmation.
- A clean rebuild reproduced the function and version comparisons. The local CMS signature was verified.
- The configuration enabling `rproc_set_state` failed to compile with the available kernel. Enabling the Gunyah CPU memory function added an import absent from stock. These options remain under review.
- No device installation, write or physical test occurred. BTF was unavailable without `vmlinux`. Kernel acceptance remains unproven.

[Sources](../references/nx809j-msm-hw-fence/SOURCE.md) · [Code](../drivers/msm-hw-fence/) · [Result](../validation/msm-hw-fence-partial-trial.json) · [Functions](../validation/msm-hw-fence-partial-functions.json) · [CRCs](../validation/msm-hw-fence-partial-versions.json) · [Sections](../validation/msm-hw-fence-partial-runtime.json) · [Certificate](../certificates/coding-br-msm-hw-fence-partial.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/msm_hw_fence.ko PROVIDER_DIR=/path/stock-modules \
OUT=/tmp/msm-hw-fence-review TEST_PYTHON=python3 bash tools/build_msm_hw_fence.sh
~~~

O diretório de saída deve ser novo e não conter espaços ou parênteses. O script produz uma candidata sem assinatura e relatórios locais. Requer LLVM, Python, pyelftools e kmod. / Use a new output directory without spaces or parentheses. The script produces an unsigned candidate and local reports. It requires LLVM, Python, pyelftools and kmod.
