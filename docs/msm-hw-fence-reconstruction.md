# msm_hw_fence · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](msm-hw-fence-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline aprovada.** O driver sincroniza fences de hardware e integra Synx e Gunyah. A compilação limpa coincidiu em 217/217 funções ELF, 108/108 CRCs importados, 22/22 CRCs exportados e nas seções e relocações comparadas. As dependências declaradas coincidem como conjunto. Oito verificações simuladas de codificação e validação de handles passaram. A assinatura CMS local foi verificada com o certificado público de teste Coding-BR.

Os fontes C vieram do pacote local NX809J. Os cabeçalhos Synx combinam duas versões públicas, com a adaptação registrada no manifesto. A ordem dos objetos e a opção que habilita o driver por padrão foram confirmadas pelos dados do binário. A comparação anterior de 161/217 funções permanece no [registro histórico](../validation/msm-hw-fence-partial-trial.json).

Na nova configuração isolada, o vermagic coincide com o original. Duas compilações limpas geraram o mesmo binário sem assinatura. A assinatura citada acima pertence à revisão anterior. O BTF não foi gerado por falta de `vmlinux`. Alguns provedores foram atribuídos a partir das dependências declaradas. A aceitação pelo kernel e a comunicação com o hardware continuam sem teste. Nenhum módulo foi instalado ou gravado no smartphone.

## English

**Offline match passed.** This driver synchronizes hardware fences and integrates with Synx and Gunyah. A clean build matched 217/217 ELF functions, 108/108 import CRCs, 22/22 export CRCs and the compared sections and relocations. Declared dependencies match as a set. Eight simulated handle encoding and validation checks passed. The local CMS signature was verified with the public Coding-BR test certificate.

The C sources came from the local NX809J package. The Synx headers combine two public versions, with the adaptation recorded in the source manifest. Object order and the default-enable setting were checked against the binary. The earlier 161/217 comparison remains in the [historical record](../validation/msm-hw-fence-partial-trial.json).

Vermagic matches in the new isolated configuration. Two clean builds produced the same unsigned binary. The signature mentioned above belongs to the earlier review. BTF was unavailable without `vmlinux`. Some providers were attributed using declared dependencies. Kernel acceptance and hardware communication remain untested. No module was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-msm-hw-fence/SOURCE.md) · [Código / Code](../drivers/msm-hw-fence/) · [Auditoria / Audit](../validation/msm-hw-fence-candidate.json) · [Funções / Functions](../validation/msm-hw-fence-functions.json) · [CRCs](../validation/msm-hw-fence-versions.json) · [Seções / Sections](../validation/msm-hw-fence-runtime.json) · [Certificado / Certificate](../certificates/coding-br-msm-hw-fence.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/msm_hw_fence.ko PROVIDER_DIR=/path/stock-modules \
OUT=/tmp/msm-hw-fence-review TEST_PYTHON=python3 bash tools/build_msm_hw_fence.sh
~~~

Use uma pasta de saída nova, sem espaços ou parênteses. Requer LLVM, Python, pyelftools e kmod. O script gera um candidato sem assinatura. A compilação usa a tabela de símbolos de diagnóstico fornecida, pois o diretório do kernel não contém `Module.symvers`. / Use a new output directory without spaces or parentheses. LLVM, Python, pyelftools and kmod are required. The script produces an unsigned candidate and uses the supplied diagnostic symbol table because the kernel output lacks `Module.symvers`.

## Revisão offline atual / Current offline review

[Resumo](../validation/msm-hw-fence-offline-review.json) · [Funções](../validation/msm-hw-fence-offline-functions.json) · [CRCs](../validation/msm-hw-fence-offline-versions.json) · [Runtime](../validation/msm-hw-fence-offline-runtime.json) · [Metadados](../validation/msm-hw-fence-offline-metadata.json).

SHA-256 sem assinatura / unsigned SHA-256 `1809d390d60181e36ad013944bfcfa6ea6c688a3c046cd4d910300635a55ea3b`. Os provedores Gunyah e SCM permanecem inferidos. / Gunyah and SCM providers remain inferred.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-msm-hw-fence-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
