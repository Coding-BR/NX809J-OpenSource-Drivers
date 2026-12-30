# CPUCP FAST · Reconstrução offline / Offline reconstruction

[Português](#português) · [English](#english)

## Português

O candidato `cpucp_fast` recebe mensagens de mailbox e encaminha alterações de CPU ao WALT. As 5/5 funções coincidem em bytes. A comparação de seções estritas passou, assim como os 15/15 CRCs de importação, os três prefixos KCFI dos callbacks e as dependências e aliases do módulo.

Quatorze CRCs vêm de objetos do kernel NX809J. O CRC de `sched_walt_oscillate` foi gerado por uma sonda do tipo publicada na fonte OnePlus e conferido no módulo original. A [revisão posterior de WALT](sched-walt-source-review.md) encontrou o corpo de `sched_walt_oscillate` e seu CRC coincidentes em um objeto parcial. O provedor completo segue sem validação. A sonda nunca é ligada como módulo.

Nenhuma instalação foi feita. A aceitação pelo kernel e a troca real de mensagens com o hardware seguem sem teste.

[Fontes e limites](../references/nx809j-cpucp-fast-source-abi/SOURCE.md) · [Relatório](../validation/source-abi/cpucp-fast/report.json) · [Funções](../validation/source-abi/cpucp-fast/functions.json) · [KCFI](../validation/source-abi/cpucp-fast/kcfi.json)

## English

The `cpucp_fast` candidate receives mailbox messages and forwards CPU changes to WALT. All 5 functions match in bytes. Strict section comparison passed, along with all 15 import CRCs, three callback KCFI prefixes, module dependencies and aliases.

Fourteen CRCs come from NX809J kernel objects. A type probe based on the public OnePlus source generated the `sched_walt_oscillate` CRC, which was checked against the original module. A [later WALT review](sched-walt-source-review.md) found a matching `sched_walt_oscillate` body and CRC in a partial object. The complete provider remains unverified. The probe is never linked as a module.

Nothing was installed. Kernel acceptance and actual hardware messaging remain untested.

[Sources and limits](../references/nx809j-cpucp-fast-source-abi/SOURCE.md) · [Report](../validation/source-abi/cpucp-fast/report.json) · [Functions](../validation/source-abi/cpucp-fast/functions.json) · [KCFI](../validation/source-abi/cpucp-fast/kcfi.json)

## Reprodução / Reproduction

~~~sh
python3 tools/build_source_diagnostic.py --module cpucp_fast \
  --reference nx809j-cpucp-fast-source-abi \
  --kernel-source /path/kernel_platform/common --kernel-out /path/prepared-kernel-output \
  --stock /path/cpucp_fast.ko --provider-stock /path/sched-walt.ko \
  --test-python /path/venv/bin/python3 --output /path/new-output
~~~

Requer Clang Android 19 r536225, Kbuild ARM64, `modprobe` e pyelftools. / Requires Android Clang 19 r536225, ARM64 Kbuild, `modprobe` and pyelftools.
