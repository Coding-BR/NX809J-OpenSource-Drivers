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

## Perfil de configuração / Configuration profile

O [ensaio de configuração](../validation/kgsl-canoe-profile.json) usou as opções booleanas de `canoe_perf_gpuconf`, exceto SYNX. O objeto resultante teve 1.275 coincidências brutas entre 2.641 símbolos, ante 1.241 na configuração inicial. O perfil completo falhou por diferenças nas declarações da fila SYNX. O original importa sete funções SYNX, portanto esta variante ainda omite funcionalidade necessária. CRCs e runtime permanecem pendentes.

The diagnostic used the profile's boolean options with SYNX omitted. It produced 1,275 raw matches among 2,641 symbols, compared with 1,241 initially. The complete profile failed due to SYNX queue declaration differences. Stock imports seven SYNX functions, so this variant remains incomplete.

~~~sh
bash tools/build_kgsl_nubia_review.sh /path/public-checkout \
  "$KERNEL_SOURCE" "$KERNEL_OUT" /path/new-output canoe-without-synx
~~~

## SYNX e filas HFI v2 / SYNX and HFI v2 queues

O perfil completo compilou após adaptar os tipos de fila para os tipos públicos HFI v2 de `msm_hw_fence.h`. O [patch](../references/nx809j-kgsl-nubia/hfi-v2.patch) usa cabeçalhos públicos SYNX e preserva as opções booleanas do perfil Canoe. O tamanho da tabela v2 é 64 bytes. Os campos usados ficam nos deslocamentos 0x4c, 0x50, 0x80 e 0xc0 a partir da base da tabela, iguais aos acessos observados nessa rotina do original. A associação é uma hipótese de layout ainda sujeita à validação dos demais consumidores.

O perfil HFI v2 foi recompilado pelo script e reproduziu as contagens. O [objeto recompilado](../validation/kgsl-hfi-v2-profile.json) tem 2.641 símbolos e 1.275 coincidências brutas. O módulo final, CRCs e runtime permanecem pendentes. / The full profile compiled with public SYNX headers and HFI v2 queue types. The observed offsets agree for this routine. Other consumers, module CRCs and runtime remain unverified.

~~~sh
bash tools/build_kgsl_nubia_review.sh /path/public-checkout \
  "$KERNEL_SOURCE" "$KERNEL_OUT" /path/new-output canoe-hfi-v2
~~~

## CRCs dos provedores do kernel / Kernel provider CRCs

A [comparação de CRCs](../validation/kgsl-kernel-crc-review.json) foi executada com o objeto HFI v2. O Kbuild gerou os CRCs a partir dos fontes do kernel preparado, usando `KBUILD_GENDWARFKSYMS_STABLE=1`. A identidade dos fontes foi verificada por SHA-256. A busca adicional de declarações de exportação está fixada em [kernel-export-candidates.json](../references/nx809j-kgsl-nubia/kernel-export-candidates.json).

Dos 495 símbolos indefinidos no objeto, 429 têm CRC igual ao importado pelo original, 2 têm CRC diferente, 57 ainda não têm provedor fixado neste levantamento e 7 têm CRC gerado sem versão correspondente nas importações do original. Os dois divergentes são `sched_set_fifo` e `set_user_nice`. A comparação dos símbolos indefinidos também registra 21 presentes apenas na candidata e 61 apenas no original. `__this_module` é um símbolo especial de módulo. O relatório contém os nomes e a origem de cada CRC observado.

A primeira tentativa incluiu `mm/nommu.c` apesar de o kernel usar MMU e falhou. O script passou a excluir esse alvo incompatível com a configuração e a segunda compilação terminou com código zero. A cobertura de CRC não comprova ligação do módulo, equivalência funcional ou funcionamento no aparelho. Nenhum módulo foi instalado.

The [CRC report](../validation/kgsl-kernel-crc-review.json) compares Kbuild-generated CRCs with stock imports. Of 495 undefined symbols, 429 match, 2 differ, 57 lack a pinned provider in this review and 7 have generated CRCs without corresponding stock import versions. The differing symbols are `sched_set_fifo` and `set_user_nice`. The raw undefined-symbol comparison also shows 21 candidate-only and 61 stock-only names. The first build selected the incompatible NOMMU source; the corrected build completed successfully. Module linking, runtime equivalence and device operation remain unverified.

~~~sh
python3 tools/collect_kernel_import_crc.py "$KERNEL_SOURCE" "$KERNEL_OUT" \
  /path/to/candidate/msm_kgsl.o /path/to/stock/msm_kgsl.ko /path/to/report.json \
  --build --build-log /path/to/kernel-build.log
~~~

O comando requer a árvore preparada, o mesmo compilador no PATH, `llvm-nm` e `modprobe`. Sem `--build`, ele lê os CRCs já presentes nos arquivos `.cmd`. / The command requires the prepared tree, the same compiler on PATH, `llvm-nm` and `modprobe`. Without `--build` it reads existing `.cmd` files.
