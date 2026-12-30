# soc_fan · Reconstrução parcial / Partial reconstruction

## Português

**Parcial, sem instalação.** A candidata recupera o registro da plataforma `soc,fan`, a leitura da árvore de dispositivos, PWM, níveis, alimentação e contagem de pulsos. Os atributos sysfs ficam no grupo `fan`. A implementação foi inferida do módulo original e das interfaces locais. Consulte a [procedência](../references/nx809j-soc-fan/SOURCE.md).

Os 41/41 CRCs de importação e 12/12 prefixos KCFI emitidos coincidem. Três das 15 funções examinadas não têm prefixo. Quatro funções coincidem em bytes brutos. As seções de execução ainda diferem. Os metadados comparados, incluindo `vermagic`, coincidem nesta compilação. Duas compilações limpas produziram o mesmo SHA-256.

A emulação comparou 3.072 cenários de controle com serviços simulados. Outros 228 casos examinaram inicialização e falhas. A candidata libera IRQ, GPIO, temporizador, objeto sysfs e referência do regulador. Uma remoção com a ventoinha ativa foi testada em emulação. A candidata também serializa a associação e rejeita uma segunda instância.

As diferenças deliberadas incluem aceitar um regulador já habilitado, rejeitar um nó sem PWM válido e tratar erro de conversão GPIO–IRQ. Os dados do dispositivo só são publicados após a criação do grupo sysfs. O estado do regulador quando compartilhado com outros consumidores continua pendente de revisão. A rotação real, a temporização, a concorrência e a aceitação pelo kernel do aparelho permanecem sem teste. Nada foi assinado ou instalado.

## English

**Partial, without installation.** The candidate recovers the `soc,fan` platform registration, device-tree parsing, PWM, levels, power and pulse counting. Sysfs attributes are in the `fan` group. The implementation was inferred from stock and local interfaces. See [provenance](../references/nx809j-soc-fan/SOURCE.md).

All 41 import CRCs and 12 emitted KCFI prefixes match. Three of the 15 examined functions have no prefix. Four functions match as raw bytes. Runtime sections still differ. Compared metadata, including `vermagic`, matches in this build. Two clean builds produced the same SHA-256.

Emulation compared 3,072 control scenarios with mocked services. Another 228 cases examined probe and failure paths. The candidate releases IRQ, GPIO, timer, sysfs object and regulator references. One active-fan removal was tested in emulation. Binding is serialized and a second instance is rejected.

Intentional differences include accepting an already-enabled regulator, rejecting a node without a valid PWM and handling GPIO-to-IRQ conversion errors. Driver data is published after sysfs creation succeeds. Shared-regulator behavior remains open for review. Real rotation, timing, concurrency and device-kernel acceptance remain untested. Nothing was signed or installed.

## Evidências / Evidence

[Code](../drivers/soc_fan/) · [Summary](../validation/soc-fan-trial.json) · [Ghidra](../validation/soc-fan-ghidra-review.json) · [Control](../validation/soc-fan-offline-emulation.json) · [Probe and removal](../validation/soc-fan-offline-probe-emulation.json) · [CRCs](../validation/soc-fan-offline-versions.json) · [KCFI](../validation/soc-fan-offline-kcfi.json) · [Functions](../validation/soc-fan-offline-functions.json) · [Runtime](../validation/soc-fan-offline-runtime.json) · [Metadata](../validation/soc-fan-offline-metadata.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/soc_fan.ko OUT=/tmp/new-fan-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_soc_fan_review.sh
~~~

Use o Clang Android do projeto e uma pasta de saída nova. A ferramenta compila e compara arquivos locais. A emulação exige pyelftools e Unicorn. / Use the project Android Clang and a new output directory. The tool only builds and compares local files. Emulation requires pyelftools and Unicorn.

## Revisão posterior / Subsequent review

A [revisão de referências do regulador](soc-fan-owned-trial.md) corrigiu a contagem de uso compartilhado e o gancho de PWM da emulação. Os resultados anteriores correspondem à versão anterior da candidata. Duas novas compilações, 768 comparações delimitadas, 228 casos de ciclo de vida e 32 casos de referências foram verificados. A candidata está assinada localmente. O original permanece ativo no aparelho. / The prior results refer to the earlier candidate. Physical testing remains pending.
