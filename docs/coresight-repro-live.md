# CoreSight · reprodução e dependências / reproducibility and dependencies

Duas compilações independentes produziram o SHA-256 `7a1638383ed46087a078fcc5e205b7b9e6fc20b4d68c9d5f38ffc5ccfffb49f3`. Os 172 corpos de função coincidem em bytes, assim como 113 CRCs de importação gerados do kernel, 56 exportações e 55 marcas KCFI identificadas. O runtime normalizado e os campos de metadados comparados coincidem. A comparação usa as regras do relatório de ABI e não demonstra funcionamento físico.

Two independent builds produced the same SHA-256. All 172 function bodies, 113 kernel-generated import CRCs, 56 exports and 55 identified KCFI tags matched. Normalized runtime and compared metadata also matched. This is an offline comparison.

A coleta somente de leitura confirmou o arquivo e o Build ID originais em execução. Há 16 módulos dependentes carregados, incluindo `msm_kgsl`. O original também existe no ramdisk. Não aparece na lista explícita de carga nem na cadeia estática de `modules.dep` examinada. Carregamento dinâmico permanece possível. A candidata não foi assinada nem instalada. A substituição exige analisar os dependentes e a origem efetivamente carregada, além de recuperação verificada e autorização específica.

Read-only inspection confirmed the stock file and running Build ID. Sixteen loaded modules depend on CoreSight, including `msm_kgsl`. A stock copy also exists in the ramdisk. The examined load list and static `modules.dep` chain do not reach it. Runtime requests remain possible. The candidate was not signed or installed. Replacement requires dependent-module review, verification of the loaded copy, recovery and specific authorization.

[Auditoria / Audit](../validation/coresight-repro-live-20270101.json) · [Fonte e ABI / Source and ABI](source-abi-existing-candidate-batch.md)

## Reprodução / Reproduction

Use dois diretórios de cache novos e independentes. Os comandos de compilação gravam somente no computador. / Use two new independent cache directories. Build commands write locally only.

~~~sh
for cache in "$CACHE_A" "$CACHE_B"; do
  "$TEST_PYTHON" tools/build_source_abi_batch.py \
    --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
    --stock-directory "$STOCK_DIR" --test-python "$TEST_PYTHON" \
    --cache "$cache" --jobs 1 coresight
done
"$TEST_PYTHON" tools/audit_source_build_repro.py \
  --stock "$STOCK_DIR/coresight.ko" \
  --first "$CACHE_A/coresight/module/coresight.ko" \
  --second "$CACHE_B/coresight/module/coresight.ko" \
  --report-first "$CACHE_A/coresight/report.json" \
  --report-second "$CACHE_B/coresight/report.json" \
  --overlaps validation/vendor-boot-module-overlaps.json --adb "$ADB"
~~~
