# governor_msm_adreno_ro · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](governor-msm-adreno-ro-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

[Português](#português) · [English](#english)

## Português

**Estado na pré-verificação. Imagem verificada localmente.** O governador registra a política imutável `msm-adreno-ro` no devfreq. Seus callbacks retornam zero sem modificar a frequência recebida.

A auditoria local confirmou 6/6 funções, 4/4 CRCs de importação, seções e relocações normalizadas coincidentes. Os 12 cenários simulados passaram e a assinatura PKCS#7 Coding-BR foi verificada. O prefixo de release de `vermagic` difere do original.

### Preparação e limites

O NX809J estava no slot A, com boot concluído, SELinux enforcing e atualização sem atividade. O módulo original estava live, com refcount zero e sem holders. O identificador de compilação e o hash do arquivo coincidiram com o original. O dispositivo devfreq da GPU estava presente, mas o arquivo de governador não estava disponível para leitura. A política efetivamente usada pela GPU permanece sem confirmação.

O par de ensaio está em `.build/governor-adreno-ro-prepared/test/` e o par anterior em `.build/governor-adreno-ro-prepared/recovery/`. O par anterior coincidiu com as partições ativas. Somente `governor_msm_adreno_ro.ko` mudou. Os 319 caminhos preservaram modo, proprietário e atributos. A verificação AVB passou, com os outros 23 descritores preservados. A imagem usa LZ4HC com limite de cluster de 16 KiB.

A aceitação pelo kernel, o registro do governador e o comportamento da frequência da GPU continuam sem teste. Uma falha pode afetar o boot ou a frequência da GPU. A confiança do kernel na chave local segue pendente.

A gravação de `vendor_dlkm_a` e `vbmeta_a` pelo TWRP e a reinicialização exigem autorização específica. Antes de gravar, conferir slot, estado de atualização, mapeamentos, tamanhos e hashes. Manter o par de recuperação disponível. Após o boot, a sonda de leitura confere identidade e estado do módulo. A frequência da GPU exige validação separada.

## English

**Preflight state. Local image verification passed.** The governor registers the immutable `msm-adreno-ro` devfreq policy. Its callbacks return zero without changing the supplied frequency.

The local audit matched 6/6 functions, 4/4 import CRCs and normalized sections and relocations. Twelve simulated scenarios passed and the Coding-BR PKCS#7 signature was verified. The vermagic release prefix differs from the original.

### Preparation and limits

The NX809J was on slot A with boot complete, SELinux enforcing and no update in progress. The original module was live with zero references and no holders. Its build ID and file hash matched the original. The GPU devfreq device was present, but its governor file was unavailable for reading. The policy used by the GPU remains unconfirmed.

The test pair is in `.build/governor-adreno-ro-prepared/test/` and the prior pair is in `.build/governor-adreno-ro-prepared/recovery/`. The prior pair matched the active partitions. Only `governor_msm_adreno_ro.ko` changed. All 319 paths retained their mode, ownership and attributes. AVB verification passed with the other 23 descriptors unchanged. The image uses LZ4HC with a 16 KiB cluster limit.

Kernel acceptance, governor registration and GPU frequency behavior remain untested. A failure could affect boot or GPU frequency. Kernel trust in the local key remains unproven.

Writing `vendor_dlkm_a` and `vbmeta_a` through TWRP and rebooting require specific authorization. Before writing, check the slot, update state, mappings, sizes and hashes. Keep the recovery pair available. After boot, the read-only probe checks module identity and state. GPU frequency needs separate validation.

[Hashes e evidências / Hashes and evidence](../validation/governor-msm-adreno-ro-image-preflight.json) · [Auditoria / Audit](../validation/governor-msm-adreno-ro-candidate.json) · [Fontes / Sources](../references/nx809j-governor-msm-adreno-ro/SOURCE.md) · [Preparador / Preparer](../tools/prepare_governor_msm_adreno_ro_image.py) · [Sonda / Probe](../tools/probe_governor_msm_adreno_ro_trial.py)
