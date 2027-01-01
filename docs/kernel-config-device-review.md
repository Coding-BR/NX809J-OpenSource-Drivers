# Configuração do kernel do aparelho / Device kernel configuration

## Resultado

A configuração foi lida de `/proc/config.gz` por ADB, sem gravar no aparelho. A coleta local contém 6.398 símbolos. A configuração histórica usada nos builds anteriores apresentou 18 valores diferentes. Após executar `olddefconfig` com as ferramentas Android correspondentes, os 6.401 valores da união coincidem ao tratar símbolos ausentes como `n`. A árvore local emitiu três símbolos adicionais desativados. O [relatório](../validation/kernel-config-device-review-20270101.json) registra os valores e hashes.

The device configuration was read over ADB without writing to the phone. The historical build configuration differed in 18 values. With the matching Android tools, `olddefconfig` produced no value differences across the union of 6,401 symbols when absent symbols are treated as `n`. Three disabled symbols are present only in the local result. This does not establish identical kernel source or a matching kernel binary.

## Ferramentas e preparação / Tools and preparation

O compilador Rust oficial Android 12909517, bindgen 0.69.5 e pahole 1.25 foram obtidos de revisões fixas. O [manifesto](../references/android-kernel-config-tools/manifest.json) registra repositórios, revisões, licenças, hashes SHA-256 e objetos Git. O código-fonte da biblioteca Rust e a biblioteca padrão do host tiveram suas árvores Git verificadas. Os binários permanecem locais. O [utilitário](../tools/fetch_android_config_review_tools.py) foi executado em uma pasta nova e verificou todos os objetos.

The pinned Android prebuilts and Rust source were verified against the manifest. The existing Android Clang r536225 supplies Clang and libclang. The historic kernel tree has no Git revision available in this checkout. Its Makefile SHA-256 is `67c73e2fb229d8b0be7cbb24076c95a827e5e72100e17bcd623c8403339543d6` and its modpost source SHA-256 is `58dcace630b6d46430edd427aee028a7d0a44912db250cec512181300e9b2baa`. These hashes identify individual files only. The tree's provenance and complete revision remain unverified.

`modules_prepare` completed, including the Rust objects. Host tools were built with GCC using `-std=gnu11 -Wno-error=discarded-qualifiers` to accommodate the host C library's const-qualified string declarations. The target configuration was preserved. The prepared config SHA-256 is `693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b`. The device's decompressed config SHA-256 is `be5ff2bf6ef47c79a6288e0d6c2191949a867c031171aece6cc9cb3a3e0c3b0a`.

## Limites da integração / Integration limits

The local `kernelrelease` is `6.12.23-4k`; the running device reports a longer Android release. The stock `zte_tpd` module's vermagic starts with `6.12.23-maybe-dirty-4k`. These are separate observations. No release string was forced.

Two independent builds of the reconstructed `zte_tpd.o` produced identical SHA-256 `423d81c21bc3187471c117ca86955dfd1268d5df0e76afb896768b822dc1f099`. The [normalized function comparison](../validation/zte-tpd-device-config-object-functions-20270101.json) matches 112 of 359 stock names. The comparator now recognizes the same `__this_module` reference before and after final linking, with a [regression test](../tools/test_compare_zte_tpd_functions.py). The matching name set is unchanged from the earlier diagnostic .ko comparison. This is an intermediate object comparison, not a complete module or a hardware test.

Final modpost with the device-derived config stopped because `protected_module_names_list` is missing from the historic source tree. No substitute list was invented. The config also names `abi_symbollist.raw` for trimmed symbols, and `modules_prepare` does not produce a complete kernel `Module.symvers`. The earlier diagnostic symbol table is not a substitute for the complete kernel build. Obtain the matching build artifacts and provenance before approving a final module. No module was installed or loaded in this review.

## Reproduzir / Reproduce

Use Linux x86-64, Python 3.12 or newer, the usual kernel build prerequisites, the historical source tree and Android Clang. Set the variables to local paths. The output directories must be new. The download uses official Android sources and verifies pinned hashes and Git trees.

```bash
export TOOLS=/path/to/new-android-tools
export CLANG=/path/to/clang-r536225
export SRC=/path/to/kernel-historico
export WORK=/path/to/new-review
export DEVICE_CONFIG=/path/to/device-config.gz
export LOCAL_CONFIG=/path/to/historical.config
python3 tools/fetch_android_config_review_tools.py --output "$TOOLS"
mkdir "$WORK" "$WORK/kbuild"
gzip -dc "$DEVICE_CONFIG" > "$WORK/kbuild/.config"
```

Then run

```bash
export R="$TOOLS/rust/linux-x86/1.82.0"
export PATH="$TOOLS/build-tools/linux-x86/bin:$R/bin:$TOOLS/clang-tools/linux-x86/bin:$CLANG/bin:$PATH"
export LD_LIBRARY_PATH="$R/lib:$R/lib64:${LD_LIBRARY_PATH:-}"
export LIBCLANG_PATH="$CLANG/lib"
export RUST_LIB_SRC="$TOOLS/rust-library"
make -C "$SRC" O="$WORK/kbuild" ARCH=arm64 LLVM=1 HOSTCC=gcc HOSTCXX=g++ \
  'HOSTCFLAGS=-std=gnu11 -Wno-error=discarded-qualifiers' olddefconfig
python3 tools/compare_kernel_configs.py --device "$DEVICE_CONFIG" \
  --local "$LOCAL_CONFIG" --prepared "$WORK/kbuild/.config"
make -C "$SRC" O="$WORK/kbuild" ARCH=arm64 LLVM=1 HOSTCC=gcc HOSTCXX=g++ \
  'HOSTCFLAGS=-std=gnu11 -Wno-error=discarded-qualifiers' -j8 modules_prepare
```

The comparison reports values and hashes only. Three unit tests run with `python3 tools/test_compare_kernel_configs.py`. Device configuration and compiled binaries are not committed.
