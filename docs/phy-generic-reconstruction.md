# phy-generic · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Comparação offline aprovada.** O transceptor USB genérico coincide em 14/14 funções, 32/32 entradas de versão, 5/5 exportações e nas seções e relocações comparadas. A emulação local da chamada de registro também passou.

O build anterior usou Clang 12414805 e coincidiu em 13/14 funções. Com o [Clang 12833971](../references/android-clang-r536225-12833971/SOURCE.md), a sequência de inicialização da estrutura também coincidiu. A assinatura PKCS#7 foi verificada com o certificado público Coding-BR.

Os CRCs de importação vieram da tabela diagnóstica. O prefixo de release de `vermagic` difere. Aceitação pelo kernel e funcionamento físico permanecem sem teste. Nada foi instalado ou carregado.

[Fontes](../references/linux-phy-generic/SOURCE.md) · [Código](../drivers/phy_generic/) · [Auditoria](../validation/phy-generic-candidate.json) · [Emulação](../validation/phy-generic-register-emulation.json) · [Seções](../validation/phy-generic-runtime-comparison.json) · [Funções](../validation/phy-generic-function-comparison.json) · [Certificado](../certificates/coding-br-phy-generic.pem).

## English

**Offline comparison passed.** The generic USB transceiver matches in 14/14 functions, 32/32 version entries, 5/5 exports and the compared sections and relocations. Local emulation of the registration call also passed.

The earlier build used Clang 12414805 and matched 13/14 functions. With [Clang 12833971](../references/android-clang-r536225-12833971/SOURCE.md), structure initialization matched as well. The PKCS#7 signature was verified with the public Coding-BR certificate.

Import CRCs came from the diagnostic table. The `vermagic` release prefix differs. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded.

[Source](../references/linux-phy-generic/SOURCE.md) · [Code](../drivers/phy_generic/) · [Audit](../validation/phy-generic-candidate.json) · [Emulation](../validation/phy-generic-register-emulation.json) · [Sections](../validation/phy-generic-runtime-comparison.json) · [Functions](../validation/phy-generic-function-comparison.json) · [Certificate](../certificates/coding-br-phy-generic.pem).

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build \
SYMVERS=/path/diagnostic.symvers STOCK=/path/phy-generic.ko \
OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_phy_generic.sh
~~~

Use Clang 12833971 in `PATH`. The Python environment needs pyelftools and Unicorn 2.1.2. The private signing key stays local.
