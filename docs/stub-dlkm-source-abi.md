# stub_dlkm · revisão de fonte / source review

## Português

A candidata pública SM8850 passou na comparação offline de 4/4 corpos de funções, seções normalizadas, dependências e 5/5 CRCs de importação gerados de objetos do kernel. O módulo não exporta símbolos. A fonte do driver recebeu os metadados Coding-BR já presentes no projeto. A comparação não prova equivalência física. Nenhuma instalação, assinatura ou teste no aparelho ocorreu nesta rodada.

## English

The public SM8850 candidate passed offline comparison of 4/4 function bodies, normalized sections, dependencies and all five import CRCs generated from kernel objects. The module exports no symbols. Its source retains the existing Coding-BR metadata. This comparison does not establish physical equivalence. No installation, signing or device test took place in this round.

[Source provenance](../references/nx809j-stub-dlkm-source-manifest.json) · [Kernel providers](../references/nx809j-stub-dlkm-source-abi/kernel-providers.json) · [Report](../validation/stub-dlkm-source-abi-candidate.json) · [Comparisons](../validation/source-abi/stub-dlkm/)

~~~sh
python3 tools/build_source_diagnostic.py --module stub_dlkm \
  --reference nx809j-stub-dlkm-source-abi --kernel-source /path/kernel-source \
  --kernel-out /path/prepared-kernel-out --stock /path/stub_dlkm.ko \
  --test-python /path/venv/bin/python3 --output /path/new-output
~~~

Requer Clang Android 12833971 e Kbuild ARM64 preparado. / Requires Android Clang 12833971 and prepared ARM64 Kbuild.
