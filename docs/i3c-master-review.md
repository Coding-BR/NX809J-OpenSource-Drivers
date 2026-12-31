# I³C GENI · revisão e ensaio / review and trial

## Português

O candidato `i3c-master-msm-geni` foi recompilado duas vezes em diretórios limpos. Os dois arquivos são idênticos. A revisão original encontrou 74/74 corpos de função brutos, 134/134 CRCs de importação e 42/42 prefixos KCFI identificáveis. O novo build também passou na comparação normalizada com a cópia assinada. Não se afirma igualdade integral dos arquivos ELF.

Os 134 CRCs abrangem 123 símbolos do kernel e 11 de `msm_gpi`, `pinctrl_msm` e `qcom_ipc_logging`. Os três estavam carregados na coleta somente de leitura. Os 11 CRCs foram conferidos nas exportações dos binários originais de referência do vendor_boot. A origem e revisão dos arquivos estão no [manifesto](../references/nx809j-i3c-master-msm-geni-strict/sources.json).

A comparação normalizada cobre as seções e relocações examinadas. Dados nomeados e etiquetas de alocação não são diretamente idênticos. O Kbuild avisou que o `Module.symvers` global e o `vmlinux` estavam ausentes. Foram fornecidos símbolos dos provedores e os CRCs resultantes foram comparados. BTF não foi gerado. Consulte a [recompilação](../validation/i3c-master-current-rebuild.json), [runtime](../validation/i3c-master-current-runtime.json), [KCFI](../validation/i3c-master-current-kcfi.json), [CRCs](../validation/i3c-master-current-versions.json) e [provedores](../validation/i3c-master-current-provider-check.json).

A cópia assinada Coding-BR e as imagens locais passaram nas verificações. **O candidato Coding-BR foi instalado e está ativo.** O [ensaio no aparelho](../validation/i3c-master-device-result.json) confirmou boot, SHA-256, Build ID e registro do driver. Há zero controladores vinculados. Transferências I³C, suspensão e retomada seguem sem comprovação.

### Ensaio

A [preparação das imagens](../validation/i3c-master-image-preflight.json) partiu do par ZLOG verificado no slot A. Todos os arquivos extraídos foram comparados e somente o módulo alvo mudou. Os 319 caminhos preservaram os metadados examinados. A assinatura AVB, a árvore de hashes e os outros 23 descritores foram verificados. Uma imagem anterior foi rejeitada após divergência na extração de outro módulo. O agrupamento de 262144 bytes passou na nova verificação.

O ensaio autorizado confirmou o TWRP e a leitura do par de recuperação antes da gravação. A gravação exigiu autorização específica para `vendor_dlkm_a` e `vbmeta_a`, acesso confirmado ao TWRP e um par de recuperação verificado. Os scripts [de gravação](../tools/write_i3c_master_trial.sh) e [de restauração](../tools/restore_i3c_master_trial.sh) conferem hashes, tamanhos e partições. Nenhum reinicia o aparelho. A [sondagem](../tools/probe_i3c_master_device.py) é somente de leitura. O [compilador](../tools/build_i3c_master_review.sh) e o [preparador](../tools/prepare_i3c_master_trial_image.py) operam localmente. A chave privada AVB do ensaio não é publicada.

## English

Two clean builds matched byte for byte. The earlier stock comparison found 74 matching raw function bodies, 134 import CRCs and 42 identifiable KCFI prefixes. The new build also matched the signed copy under normalized comparison. Full ELF equality is not claimed. Named data and allocation tags differ directly. BTF was not generated because vmlinux was unavailable.

The 11 module-provider CRCs were checked against stock vendor_boot reference exports. All three provider names were observed loaded. The local image pair passed file-content, metadata and AVB checks. An earlier image was rejected after another module differed on extraction. **The Coding-BR candidate is installed and live.** The [device trial](../validation/i3c-master-device-result.json) confirmed boot, file hash, Build ID and driver registration. No I³C controller was bound. Transfers, suspend and resume remain unverified. The authorized trial verified TWRP recovery before writing.
