# QSEECom e HDCP · cadeia recompilada offline / rebuilt offline chain

## Português

O [script](../tools/link_qseecom_proxy_review.sh) confere os hashes das fontes fixadas do `qseecom_proxy`, monta a árvore Kbuild temporária e gera os CRCs do kernel a partir dos objetos de fonte. O [manifesto](../references/nx809j-qseecom-proxy-source-abi/evidence.json) registra a origem.

Duas compilações independentes do proxy produziram o mesmo SHA-256. Coincidiram [5/5 funções](../validation/qseecom-proxy-rebuild-functions.json), [5/5 KCFI](../validation/qseecom-proxy-rebuild-kcfi.json), [3/3 CRCs de importação e 5/5 de exportação](../validation/qseecom-proxy-rebuild-versions.json). A [comparação das seções](../validation/qseecom-proxy-rebuild-runtime.json) e os [metadados](../validation/qseecom-proxy-rebuild-metadata.json) passaram.

O HDCP foi ligado com esse proxy recém-compilado, além dos provedores `smcinvoke_dlkm` e `qcom-scm` já disponíveis. Coincidiram [78/78 funções](../validation/hdcp-rebuilt-qsee-functions.json), [16/16 KCFI](../validation/hdcp-rebuilt-qsee-kcfi.json) e as [seções normalizadas](../validation/hdcp-rebuilt-qsee-runtime.json). A [proveniência dos CRCs](../validation/hdcp-rebuilt-qsee-provider-evidence.json) identifica o novo proxy. [Hashes e reprodução](../validation/qseecom-hdcp-rebuild-reproducibility.json).

O Kbuild avisou sobre a ausência do Module.symvers global e omitiu BTF sem vmlinux. Nenhum módulo foi assinado ou instalado nesta rodada. O teste não comprova funcionamento no aparelho. A contagem de módulos distintos permanece inalterada.

## English

The [script](../tools/link_qseecom_proxy_review.sh) verifies pinned `qseecom_proxy` source hashes, stages a temporary Kbuild tree and generates kernel CRCs from source objects. The [manifest](../references/nx809j-qseecom-proxy-source-abi/evidence.json) records provenance.

Two proxy builds produced the same SHA-256. [5/5 functions](../validation/qseecom-proxy-rebuild-functions.json), [5/5 KCFI](../validation/qseecom-proxy-rebuild-kcfi.json), [3/3 import and 5/5 export CRCs](../validation/qseecom-proxy-rebuild-versions.json) matched. [Section comparison](../validation/qseecom-proxy-rebuild-runtime.json) and [metadata](../validation/qseecom-proxy-rebuild-metadata.json) passed.

HDCP was linked with the newly built proxy and the existing `smcinvoke_dlkm` and `qcom-scm` providers. [78/78 functions](../validation/hdcp-rebuilt-qsee-functions.json), [16/16 KCFI](../validation/hdcp-rebuilt-qsee-kcfi.json) and [normalized sections](../validation/hdcp-rebuilt-qsee-runtime.json) matched. [CRC provenance](../validation/hdcp-rebuilt-qsee-provider-evidence.json) identifies the new proxy. [Hashes and reproduction](../validation/qseecom-hdcp-rebuild-reproducibility.json).

Kbuild warned about the missing global Module.symvers and skipped BTF without vmlinux. No module was signed or installed in this round. Hardware functionality remains untested. The distinct module count is unchanged.

## Reproduzir / Reproduce

~~~sh
bash tools/link_qseecom_proxy_review.sh "$KERNEL_SOURCE" "$KERNEL_OUT" /path/new-output /path/stock/qseecom_proxy.ko
~~~

Use Clang r536225, kmod e Python com pyelftools. / Use Clang r536225, kmod and Python with pyelftools.
