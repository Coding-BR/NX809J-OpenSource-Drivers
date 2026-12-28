# aw882xx_dlkm · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](aw882xx-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline aprovada.** O módulo do amplificador de áudio Awinic foi compilado a partir do código do pacote local NX809J. As 294/294 funções ELF, 77/77 CRCs de importação, dependência `smartpa_stat_dlkm`, seções e relocações comparadas coincidiram. Não há símbolos exportados. A comparação normaliza os caminhos de compilação e registra diferenças de linha nos metadados de alocação.

Sete verificações simuladas do parser binário passaram. A assinatura PKCS#7 local foi verificada com o certificado público Coding-BR. A chave privada permanece local. O prefixo de versão do vermagic difere e os demais campos coincidem. O BTF não foi gerado por ausência de vmlinux. A aceitação pelo kernel, o funcionamento dos alto-falantes e a equivalência de comportamento em hardware continuam sem teste. Nenhum módulo foi instalado ou gravado no smartphone nesta reconstrução.

## English

**Offline match passed.** The Awinic audio amplifier module was built from the local NX809J package. All 294/294 ELF functions, 77/77 import CRCs, the `smartpa_stat_dlkm` dependency, and the compared sections and relocations matched. There are no exported symbols. The comparison normalizes build paths and records allocation metadata line differences.

Seven simulated binary parser checks passed. The local PKCS#7 signature was verified with the public Coding-BR certificate. The private key remains local. The vermagic release prefix differs while the remaining fields match. BTF was not generated because vmlinux was unavailable. Kernel acceptance, speaker operation and hardware behavior remain untested. No module was installed or written to the smartphone in this reconstruction.

[Fontes / Sources](../references/nx809j-aw882xx/SOURCE.md) · [Código / Code](../drivers/aw882xx_dlkm/) · [Auditoria / Audit](../validation/aw882xx-dlkm-candidate.json) · [Funções / Functions](../validation/aw882xx-dlkm-functions.json) · [Seções / Sections](../validation/aw882xx-dlkm-runtime.json) · [Testes / Tests](../validation/aw882xx-dlkm-host-test.txt) · [Certificado / Certificate](../certificates/coding-br-aw882xx-dlkm.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/aw882xx_dlkm.ko PROVIDER_DIR=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_aw882xx_dlkm.sh
~~~

Use Clang Android 19 r536225, arquivos de compilação ARM64 e pyelftools. O script produz um candidato sem assinatura e não acessa o aparelho. / Use Android Clang 19 r536225, ARM64 build files and pyelftools. The script produces an unsigned candidate and does not access the device.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-aw882xx-dlkm-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
