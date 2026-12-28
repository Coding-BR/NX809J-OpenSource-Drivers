# btpower · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](btpower-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline com revisão de ABI pendente.** O controle de alimentação Bluetooth apresentou 97/97 entradas de versão, 2/2 exportações e 55/55 funções com bytes idênticos. Sete verificações simuladas cobrem o registro de tensão dos reguladores.

As seções selecionadas e as relocações coincidem após comparar os objetos por nome e mapear três chaves geradas pelo compilador. O início e o fim sem nome de `.rodata` foram comparados byte a byte. A declaração CNSS foi conferida no provedor público e seu CRC coincide com o módulo original. A sondagem da declaração histórica pinctrl reproduziu o CRC original. A atribuição de AOSS, pinctrl e rfkill foi inferida das dependências. Os CRCs de importação vieram da tabela diagnóstica dos módulos originais. O prefixo de release de vermagic difere. A assinatura PKCS#7 foi verificada localmente com o certificado público Coding-BR. A confiança do kernel e o funcionamento físico permanecem sem teste. Nenhum módulo foi instalado ou carregado.

[Fontes](../references/coding-br-btpower/SOURCE.md) · [Código](../drivers/btpower/) · [Auditoria](../validation/btpower-candidate.json) · [Funções](../validation/btpower-function-comparison.json) · [Seções](../validation/btpower-runtime-comparison.json) · [Teste local](../validation/btpower-host-test.txt) · [Certificado](../certificates/coding-br-btpower-abi-review.pem).

Para reproduzir, prepare a [toolchain](../references/android-clang-r536225/SOURCE.md), o kernel e a tabela diagnóstica. Use um diretório de saída novo

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-diagnosticos.symvers STOCK=/caminho/btpower.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_btpower.sh
~~~

O Python de teste requer pyelftools. A assinatura exige uma chave privada local e `scripts/sign-file` do kernel. As chaves privadas não são publicadas.

## English

**Offline candidate with ABI review pending.** The Bluetooth power controller matched 97/97 version entries, 2/2 exports and 55/55 function byte sequences. Seven simulated checks cover regulator voltage status reporting.

Selected sections and relocations match after comparing named objects and mapping three compiler-generated keys. The unnamed `.rodata` boundaries match byte for byte. The CNSS declaration was inferred from its call site and needs target kernel ABI confirmation. The pinctrl declaration came from a historical header. Import CRCs came from the diagnostic table of original modules. The vermagic release prefix differs. The local PKCS#7 signature was verified with the public Coding-BR certificate. Kernel trust and physical behavior remain untested. No module was installed or loaded.

[Sources](../references/coding-br-btpower/SOURCE.md) · [Code](../drivers/btpower/) · [Audit](../validation/btpower-candidate.json) · [Functions](../validation/btpower-function-comparison.json) · [Sections](../validation/btpower-runtime-comparison.json) · [Host test](../validation/btpower-host-test.txt) · [Certificate](../certificates/coding-br-btpower-abi-review.pem).

The command above builds locally with the matching toolchain and diagnostic symbol table. Private keys are not published.

[Verificação pinctrl / Pinctrl probe](../validation/btpower-pinctrl-abi-probe.json). O script `tools/build_btpower_pinctrl_probe.sh` compila uma sondagem local de tipos e compara o CRC com o original. Nunca carregue a sondagem. / The script builds a local type probe and compares its CRC with stock. Never load the probe.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-btpower-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
