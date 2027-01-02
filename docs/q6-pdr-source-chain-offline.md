# PDR de áudio · revisão offline

O `q6_pdr_dlkm` foi recompilado duas vezes com fontes fixadas, CRCs gerados pelo kernel e exportações de uma compilação de `pdr_interface`. Os dois ELF têm SHA-256 `cc9462130944ed53131d4c4e75b8eace6b1a8cc4f5686cdfc5a344bd7ec9fe9a`. Coincidiram 4/4 corpos de funções, 5/5 CRCs de importação, 2/2 CRCs de exportação, 2/2 marcas KCFI e o runtime normalizado. Foram comparados `vermagic`, licença, dependências, aliases, firmware, parâmetros e softdeps. Os testes de lógica com provedores simulados passaram.

A cadeia continua parcial. O `pdr_interface` teve 14/14 corpos brutos e runtime normalizado coincidentes, mas depende de `rproc_qcom_common` parcial. A versão diagnóstica de PDR não teve seu `vermagic` corrigido. Os testes não demonstram recuperação física do domínio de áudio nem equivalência completa. Nenhuma imagem foi gravada e nenhum telefone foi acessado nesta revisão.

[Fontes e origem](../references/nx809j-q6-pdr-dlkm-source-partial/SOURCE.md) · [Auditoria](../validation/q6-pdr-source-review/audit.json) · [Cadeia de 25 provedores](../validation/q6-pdr-source-review/provider-chain.json) · [Funções](../validation/q6-pdr-source-review/functions.json) · [Runtime](../validation/q6-pdr-source-review/runtime.json) · [CRCs e tipo de exportação](../validation/q6-pdr-source-review/providers.json)

## Reprodução

Use o snapshot local do kernel 6.12.23, a configuração NX809J de SHA-256 `693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b`, Clang 12833971 e o ambiente Android do projeto. O modo `--prepared-kernel` exige a árvore preparada, copia-a para uma saída privada e recompila cada objeto de provedor auditado. Ele usa `KBUILD_NOCMDDEP=1` para evitar recompilar Rust apenas pela mudança de caminho. A [comparação de controle](../validation/prepared-kernel-comparison.json) encontrou ELF idêntico para `qcom_pdr_msg` em uma compilação completa e outra preparada. Esse controle cobre esse módulo específico.

Com as variáveis `K` (fonte do kernel), `BASE` (saída preparada), `STOCK` (diretório dos módulos originais), `OUT` (diretório novo) e `PY` (Python do projeto) definidas, execute no repositório. Use um identificador de sessão novo para cada cache.

```bash
mkdir -p "$OUT/cache"
export NX809J_PROVIDER_CACHE_SESSION="q6-pdr-local-$(date -u +%Y%m%dT%H%M%SZ)"
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/pdr_interface.ko" --test-python "$PY" \
  --output "$OUT/cache/pdr_interface" --module pdr_interface \
  --reference nx809j-pdr-interface-source-partial --provider-directory "$STOCK" \
  --provider-cache "$OUT/cache" --prepared-kernel
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/q6_pdr_dlkm.ko" --test-python "$PY" --output "$OUT/diagnostic" \
  --module q6_pdr_dlkm --reference nx809j-q6-pdr-dlkm-source-partial \
  --provider-directory "$STOCK" --provider-cache "$OUT/cache" --prepared-kernel
"$PY" tools/rebuild_q6_pdr_source_preflight.py --kernel-source "$K" \
  --diagnostic "$OUT/diagnostic" --provider "$OUT/cache/pdr_interface" \
  --stock "$STOCK/q6_pdr_dlkm.ko" --output "$OUT/version-correct"
"$PY" tools/test_vendor_offline.py q6_pdr_dlkm
```

O pré-ensaio preserva o tipo GPL das exportações PDR e gera `vermagic` com `CONFIG_LOCALVERSION="-maybe-dirty-4k"` na cópia de compilação. Os artefatos de dispositivo exigem validação e autorização próprias.

# English

Two independent `q6_pdr_dlkm` builds produced identical ELF hashes. All four function bodies, five import CRCs, two export CRCs, two KCFI tags, normalized runtime and the selected metadata matched. Host-side tests exercise callbacks, invalid domains and simulated provider errors.

The source-built `pdr_interface` matches 14/14 raw functions and normalized runtime, but its Remoteproc provider remains partial. The diagnostic PDR build has an uncorrected vermagic. Physical audio-domain recovery and full equivalence remain unverified. This review did not access the phone or write any image. The commands above reproduce the offline workflow with the project's pinned toolchain and a fresh cache session.
