# Interfaces ICE, SCM e QTEE / ICE, SCM and QTEE interfaces

## Português

A revisão adicional compilou o provedor `qcom-scm` a partir do [manifesto de fontes fixadas](../references/nx809j-boot-candidates/qcom-scm.json). Esse objeto reúne também `qtee_shmbridge`. Os dez CRCs importados pelo ICE coincidem entre o módulo original, a candidata ICE e as exportações geradas pela compilação do provedor.

Dos dez símbolos, cinco coincidem em bytes e chamadas externas diretas. Sete coincidem após normalizar chamadas internas diretas. As três diferenças restantes envolvem `qcom_scm_clear_ice_key`, `qcom_scm_config_set_ice_key` e `qcom_scm_ice_set_key`. A implementação SCM permanece parcial. A geração de CRCs e a comparação de funções não validam o comportamento do firmware.

A fonte pública OnePlus contém as funções necessárias. Uma versão LineageOS pesquisada apresentou os mesmos corpos das seis funções SCM examinadas e exigiu outras interfaces de compilação. A troca isolada do arquivo não compilou com os cabeçalhos atuais. Nenhum módulo foi instalado ou assinado.

[Resultado reproduzível](../validation/ice-scm-source-export-review.json) · [Código da verificação](../tools/verify_ice_scm_source_exports.py) · [Revisão UFS e ICE](ufs-ice-source-abi.md)

## English

This additional review compiled the `qcom-scm` provider from the [pinned source manifest](../references/nx809j-boot-candidates/qcom-scm.json). The object also includes `qtee_shmbridge`. All ten ICE import CRCs match across the original module, the ICE candidate and the source-generated provider exports.

Five of ten symbols match in raw bytes and direct external calls. Seven match after normalizing direct internal calls. The remaining differences are `qcom_scm_clear_ice_key`, `qcom_scm_config_set_ice_key` and `qcom_scm_ice_set_key`. SCM remains partial. CRCs and function comparisons do not validate firmware behavior.

The public OnePlus source contains the required functions. A researched LineageOS version had identical bodies for the six SCM functions examined and required additional build interfaces. Replacing that file alone did not compile with the current headers. Nothing was signed or installed.

## Reprodução / Reproduction

Build the ICE candidate as described in the [UFS and ICE review](ufs-ice-source-abi.md). Use a fresh output directory. / Compile a candidata ICE conforme a revisão UFS e ICE. Use uma pasta nova.

~~~sh
python3 tools/verify_ice_scm_source_exports.py \
  --kernel-source /path/kernel_platform/common --kernel-out /path/prepared-kernel-output \
  --boot-manifest /path/FULL_VENDOR_BOOT_MANIFEST.json --boot-directory /path/full_vendor_boot \
  --stock-ice /path/full_vendor_boot/qcom_ice.ko \
  --candidate-ice /path/ufs-output/provider-qcom_ice/module/qcom_ice.ko \
  --test-python /path/venv/bin/python3 --output /path/new-output
~~~

Requires the prepared ARM64 toolchain, `modprobe`, pyelftools and the pinned kernel build environment. / Requer o ambiente ARM64 preparado, `modprobe` e pyelftools.
