# sched-walt · revisão de fonte / source review

[Revisão posterior com rotinas Nubia e emulação / Later Nubia routines and emulation review](sched-walt-nbia-reconstruction.md).

## Português

A fonte pública OnePlus SM8850 foi compilada offline como objeto ARM64 relocável com o kernel NX809J preparado. A revisão encontrou 666 corpos idênticos em bytes entre 820 nomes únicos do original. A normalização de chamadas internas encontrou 688 correspondências. Os 24 CRCs exportados coincidiram com os do módulo original, incluindo `sched_walt_oscillate` (`0xfa585d9f`). O corpo desse símbolo também coincide em bytes. Isso fornece evidência de implementação para a dependência do [CPUCP Fast](cpucp-fast-source-abi.md), além da sonda de tipo anterior.

O objeto continua parcial. Faltam 91 nomes de funções do original e há nove nomes adicionais na candidata. Há diferenças de importações. A configuração não inclui recursos opcionais OPLUS ou estatísticas WALT. Foi corrigido um condicional de `core_ctl.c` para a configuração usada. Não foi produzido um módulo carregável validado. A comparação por nome agrupa símbolos duplicados e não comprova dados, relocações nem funcionamento. Nenhum módulo foi instalado ou testado no aparelho.

## English

The public OnePlus SM8850 source compiled offline into a relocatable ARM64 object against the prepared NX809J kernel. 666 function bodies matched byte for byte among 820 unique stock names. Normalizing internal calls yielded 688 matches. All 24 exported CRCs matched the original module, including `sched_walt_oscillate` (`0xfa585d9f`), whose body also matched in bytes. This adds implementation evidence for the [CPUCP Fast](cpucp-fast-source-abi.md) dependency beyond the earlier type probe.

The object remains partial. It lacks 91 stock function names and has nine additional names. Imports differ. Optional OPLUS features and WALT statistics were disabled. A `core_ctl.c` conditional was corrected for this configuration. No validated loadable module was produced. Name-based comparison collapses duplicate symbols and does not establish data, relocation or runtime equivalence. Nothing was installed or tested on the phone.

## Fontes e reprodução / Sources and reproduction

- [Fonte pública fixada](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/kernel/sched/walt)
- [Manifesto com URLs e hashes](../references/nx809j-sched-walt-source-review/source-manifest.json)
- [Configuração](../references/nx809j-sched-walt-source-review/build.json) · [Ajuste de configuração](../references/nx809j-sched-walt-source-review/core-ctl-config.patch)
- [Relatório completo](../validation/sched-walt-source-review.json) · [Script](../tools/build_sched_walt_source_review.py)

Requer Clang Android 19 build 12833971, ARM64 Kbuild preparado, `modprobe` e pyelftools. / Requires Android Clang 19 build 12833971, prepared ARM64 Kbuild, `modprobe` and pyelftools.

~~~sh
python3 tools/build_sched_walt_source_review.py \
  --kernel-source /path/kernel-source --kernel-out /path/prepared-kernel-out \
  --stock /path/sched-walt.ko --output /path/new-output
~~~

O diretório de saída deve ser novo. O script copia a saída preparada antes de compilar. / The output directory must be new. The script copies the prepared output before building.
