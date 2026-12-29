# CodeLinaro QCACLD3 137C · fonte / source

## Português

Fonte pública do [CodeLinaro](https://git.codelinaro.org/clo/la/platform/vendor/qcom-opensource/wlan/qcacld-3.0/-/commit/f201e98c46c924067e528fbcc0484841dc59ce04), revisão `f201e98c46c924067e528fbcc0484841dc59ce04`, commit `Release 5.2.1.137C` de 11 de julho de 2025. A revisão e o hash da árvore estão no [manifesto](manifest.json); as adaptações de compilação e o parser de `wifimac.dat` estão em [compatibility.patch](compatibility.patch).

O código QCACLD e duas dependências vieram do CodeLinaro. Cabeçalhos de plataforma e IPA vieram da revisão OnePlus `c368834`; o manifesto registra essa mistura de dependências. O build gerou `qca_cld3_peach_v2.ko`, SHA-256 `2296eba488cc3640d3f6ac4aa05d2f87bf3f1364ba9c133f6b7add66685d92df`. Como usou Clang r530567e e cabeçalhos de dependências mistos, as contagens de funções não são diretamente comparáveis à compilação limpa OnePlus mais recente. Não foi instalado nem testado no telefone.

Os arquivos C preservam o aviso permissivo ISC do fornecedor. O Kbuild não contém aviso de licença próprio; consulte os termos do repositório de origem.

## English

Public [CodeLinaro source commit](https://git.codelinaro.org/clo/la/platform/vendor/qcom-opensource/wlan/qcacld-3.0/-/commit/f201e98c46c924067e528fbcc0484841dc59ce04), revision `f201e98c46c924067e528fbcc0484841dc59ce04`, titled `Release 5.2.1.137C` and dated July 11, 2025. The revision and source tree hash are recorded in the [manifest](manifest.json); local build adaptations and the `wifimac.dat` parser are in [compatibility.patch](compatibility.patch).

The QCACLD source and two dependencies came from CodeLinaro. Platform and IPA headers came from OnePlus revision `c368834`; the manifest records this mixed dependency set. The build produced `qca_cld3_peach_v2.ko`, SHA-256 `2296eba488cc3640d3f6ac4aa05d2f87bf3f1364ba9c133f6b7add66685d92df`. Because it used Clang r530567e and mixed dependency headers, function-match counts are not directly comparable with the latest OnePlus clean build. It was not installed or tested on the phone.

C files retain the vendor's permissive ISC notice. Kbuild has no in-file license notice; consult the upstream repository terms.
