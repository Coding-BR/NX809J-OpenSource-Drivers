# Pesquisa de infraestrutura · Infrastructure research

## Português

Foram comparadas fontes de dez módulos em três revisões públicas. O [resultado por arquivo](2026-12-27-infrastructure-scan.json) registra links fixados, hashes, contagens de funções e falhas de compilação. Nenhum desses ensaios atingiu correspondência completa. As contagens comparam bytes das funções e não comprovam equivalência funcional.

As fontes foram Android Common [6.6](https://android.googlesource.com/kernel/common/+/c0a5051a72853684b8d1badb447b68bed00a3f92/) e [6.12](https://android.googlesource.com/kernel/common/+/e7bfa0cef142bfc8d0d7da32134301e3d6f80098/), além do [kernel comum OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8850/tree/4f5102fdbc811bcc0fd952daaa584db66d40c725). As compilações usaram os cabeçalhos locais de 6.12 e o Clang oficial [12833971](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/192fe0d378bb9cd4d4271de3e87145a1956fef40/clang-r536225/BUILD_INFO).

O experimento com funções de leitura e escrita de memória explicitamente inline no QFPROM não melhorou a correspondência. Essa variante não foi promovida. Nenhum candidato foi carregado no aparelho.

O [ensaio adicional do RMNET Core](2026-12-27-rmnet-compiler-scan.json) obteve 418/442 funções na configuração padrão e 430/442 com IPA3. As duas comparações normalizadas falharam. A tentativa anterior de 435/442 continua sendo a mais próxima.

## English

Sources for ten modules were compared across three public revisions. The [per-file results](2026-12-27-infrastructure-scan.json) record pinned links, hashes, function counts and build failures. None of these trials achieved a complete match. Function byte counts do not establish functional equivalence.

Sources came from Android Common [6.6](https://android.googlesource.com/kernel/common/+/c0a5051a72853684b8d1badb447b68bed00a3f92/) and [6.12](https://android.googlesource.com/kernel/common/+/e7bfa0cef142bfc8d0d7da32134301e3d6f80098/), plus the [OnePlus SM8850 common kernel](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8850/tree/4f5102fdbc811bcc0fd952daaa584db66d40c725). Builds used local 6.12 headers and official [Clang 12833971](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/192fe0d378bb9cd4d4271de3e87145a1956fef40/clang-r536225/BUILD_INFO).

An experiment explicitly inlining QFPROM memory access functions did not improve the match. That variant was not promoted. No candidate was loaded on the device.

The [additional RMNET Core trial](2026-12-27-rmnet-compiler-scan.json) matched 418/442 functions with the default configuration and 430/442 with IPA3. Both normalized comparisons failed. The earlier 435/442 trial remains the closest.
