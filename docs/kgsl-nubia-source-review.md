# KGSL · candidata parcial NX809J / partial candidate

A [variante](../variants/nx809j-kgsl-nubia/) usa a árvore pública [fixada](../references/nx809j-kgsl-nubia/sources.json) em `efee6f411184886b0fbdaf63fc9db36b3ed96036`. A origem como código oficial do fabricante não foi confirmada. O Kbuild gerou o objeto ARM64 composto `msm_kgsl.o` usando cabeçalhos da árvore pública e declarações SCM de uma fonte já fixada no projeto.

A [comparação](../validation/kgsl-summary.json) contou 2.715 símbolos de função no original, 2.634 na candidata e 1.241 coincidências de nome, tamanho e bytes. Os bytes incluem relocações e a contagem pode incluir nomes locais repetidos. A configuração é diagnóstica. O módulo final, CRCs de importação e exportação, runtime e hardware permanecem sem validação. Sem instalação.

The [variant](../variants/nx809j-kgsl-nubia/) uses the pinned public tree. Manufacturer provenance is unverified. The ARM64 composite object compiled with public tree headers and pinned SCM declarations. The comparison found 1,241 matching function symbols by name, size and bytes. Relocations are included in these bytes. Module linking, CRCs, runtime and hardware remain unverified. No installation.

Reproduzir com checkout da revisão fixada e cabeçalhos disponíveis. / Reproduce with the pinned checkout and its headers available.

~~~sh
bash tools/build_kgsl_nubia_review.sh /path/public-checkout \
  "$KERNEL_SOURCE" "$KERNEL_OUT" /path/new-output
~~~

A comparação usa `tools/compare_all_function_symbols.py`. O comando retorna código 1 quando há diferenças. / The comparison tool exits with code 1 when differences remain.

A compilação foi repetida a partir da variante publicada usando o script. A segunda comparação reproduziu 2.634 símbolos na candidata e 1.241 coincidências. / The published variant was rebuilt with the script and reproduced 2,634 candidate symbols and 1,241 matches.
