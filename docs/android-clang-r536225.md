# Compilador Android r536225 / Android compiler

O compilador usado nas comparações estritas foi restaurado do [AOSP fixado](../references/android-clang-r536225.json). A versão informa build 12833971, Clang 19.0.1. A árvore Git extraída coincidiu com a árvore publicada pelo AOSP, incluindo modos e links simbólicos. O SHA-256 do arquivo compactado foi calculado localmente. Os binários ficam no cache local e não são distribuídos neste repositório.

The strict comparisons use the restored AOSP compiler. The extracted Git tree matched the published tree, including executable modes and symlinks. The archive SHA-256 was calculated locally. Toolchain binaries are kept outside the repository.

## Verificação / Verification

```bash
python3 tools/verify_git_tree.py \
  "$HOME/.cache/nx809j-toolchains/clang-r536225-70a12c4f" \
  --expected aa024eb0652aa499e09b91013c563bdb291376c3
python3 -m unittest discover -s tests -p 'test_verify_git_tree.py'
```

O arquivo `NOTICE` da árvore oficial contém os avisos de licença dos componentes. / The official tree's `NOTICE` contains component license notices.
