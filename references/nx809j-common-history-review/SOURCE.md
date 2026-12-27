# Pesquisa de versões Linux / Linux version review

O [manifesto](sources.json) registra 28 builds experimentais de sete módulos, usando Linux 6.15 a 6.18. Cada entrada inclui URL, revisão, licença, hash da fonte, caminho do cache local, hashes dos módulos e contagens comparadas. Os fontes de pesquisa ficam em `.build/common-history/` na máquina de trabalho. A pasta de build é ignorada pelo Git.

The [manifest](sources.json) records 28 experimental builds of seven modules using Linux 6.15 through 6.18. Each entry includes the source URL, revision, license, hash, local cache path, module hashes and comparison counts. Research sources are cached under `.build/common-history/` on the working machine. The build directory is excluded from Git.

Nenhuma dessas versões atingiu correspondência completa de funções e CRCs. `qcom-vadc-common` manteve 2/2 entradas de versão, com 6/33 funções do original idênticas. Os demais resultados também apresentam diferenças. Os builds usam a toolchain Android r536225 e cabeçalhos do ambiente local preparado. Para `pdr_interface`, o cabeçalho interno de cada versão foi baixado e registrado. Nenhum módulo foi instalado.

None of these versions matched all functions and CRCs. `qcom-vadc-common` retained 2/2 version entries and matched 6/33 original functions. Other results also show differences. Builds used Android r536225 and the prepared local kernel headers. The matching-version internal header was downloaded and recorded for `pdr_interface`. No module was installed.
