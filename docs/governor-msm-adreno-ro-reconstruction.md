# governor_msm_adreno_ro · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](governor-msm-adreno-ro-device-trial.md) · [Pré-verificação da imagem / Image preflight](governor-msm-adreno-ro-image-preflight.md)

## Português

**Correspondência offline.** As seis funções, os quatro CRCs de importação e as seções e relocações normalizadas coincidem. Não há exportações. Os 12 cenários simulados passaram. A assinatura PKCS#7 local foi verificada. Duas compilações independentes produziram arquivos idênticos.

O governador registra uma política imutável no devfreq. Os callbacks observados retornam zero e deixam a frequência recebida inalterada. A aceitação pelo kernel e o efeito sobre a GPU no aparelho continuam sem teste. O [ensaio posterior](governor-msm-adreno-ro-device-trial.md) confirmou boot e identidade. A frequência da GPU segue sem teste.

[Fontes](../references/nx809j-governor-msm-adreno-ro/SOURCE.md) · [Código](../drivers/governor_msm_adreno_ro/) · [Auditoria](../validation/governor-msm-adreno-ro-candidate.json) · [Funções](../validation/governor-msm-adreno-ro-function-comparison.json) · [Seções](../validation/governor-msm-adreno-ro-runtime-comparison.json) · [Emulação](../validation/governor-msm-adreno-ro-emulation.json) · [Reprodução](../validation/governor-msm-adreno-ro-reproducibility.json) · [Certificado](../certificates/coding-br-governor-msm-adreno-ro.pem)

## English

**Offline match.** All six functions, four import CRCs, normalized sections and relocations match. There are no exports. All 12 simulated cases passed. The local PKCS#7 signature was verified. Two independent builds produced identical files.

The governor registers an immutable devfreq policy. The observed callbacks return zero and leave the supplied frequency unchanged. Kernel acceptance and GPU behavior on the device remain untested. The [subsequent trial](governor-msm-adreno-ro-device-trial.md) confirmed boot and identity. GPU frequency remains untested.

[Sources](../references/nx809j-governor-msm-adreno-ro/SOURCE.md) · [Code](../drivers/governor_msm_adreno_ro/) · [Audit](../validation/governor-msm-adreno-ro-candidate.json) · [Functions](../validation/governor-msm-adreno-ro-function-comparison.json) · [Sections](../validation/governor-msm-adreno-ro-runtime-comparison.json) · [Emulation](../validation/governor-msm-adreno-ro-emulation.json) · [Reproduction](../validation/governor-msm-adreno-ro-reproducibility.json) · [Certificate](../certificates/coding-br-governor-msm-adreno-ro.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/governor_msm_adreno_ro.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_governor_msm_adreno_ro.sh
~~~

Android Clang 12833971, pyelftools e Unicorn / Android Clang 12833971, pyelftools and Unicorn.
