# SPS · Preparação local / Local preparation

## Português

O `sps_drv` tem uma candidata preparada como alternativa para ensaio. [A recompilação](sps-drv-source-abi.md) foi repetida em duas pastas limpas e produziu o mesmo ELF. As 131 funções, 72 CRCs de importação, 35 de exportação e 35 prefixos KCFI coincidiram. A comparação normalizada passou. O módulo assinado **Coding-BR** passou na verificação CMS e na comparação de runtime normalizado.

A [sondagem somente de leitura](../validation/sps-drv-live-preflight.json) encontrou o SPS original ativo. O provedor `qcom_ipc_logging` e o consumidor `qce50_dlkm` têm Build IDs correspondentes aos arquivos examinados. Os três CRCs IPC e os 13 CRCs SPS usados pelo consumidor coincidem. O consumidor mantém uma referência ao SPS, portanto uma falha pode afetar serviços de criptografia e DMA.

As [imagens locais](../validation/sps-drv-image-preflight.json) foram verificadas com o par atual de recuperação. Somente o arquivo SPS mudou no conteúdo extraído. As 319 entradas mantiveram modo, proprietário e atributos estendidos. A assinatura AVB, os descritores e a árvore de integridade passaram. O par de recuperação permanece no computador.

**Não houve gravação ou teste funcional no telefone.** A autorização do SMCInvoke é um ensaio separado. Se qualquer instalação mudar o par atual, descarte estas imagens de teste e prepare outro par sobre a nova base verificada. O ensaio SPS exige autorização específica para `vendor_dlkm_a` e `vbmeta_a`, conferência do TWRP e recuperação acessível. Após o boot, ainda será necessário verificar operações reais do consumidor e suspensão/retomada.

## English

Two clean [SPS builds](sps-drv-source-abi.md) produced the same ELF. All 131 functions, 72 import CRCs, 35 export CRCs and 35 KCFI prefixes matched. Normalized runtime comparison passed. The **Coding-BR** signed module passed CMS verification and normalized runtime comparison.

The [read-only preflight](../validation/sps-drv-live-preflight.json) found stock SPS active. The `qcom_ipc_logging` provider and `qce50_dlkm` consumer had matching live Build IDs. All three IPC CRCs and the 13 SPS CRCs used by the consumer match. The consumer holds a reference to SPS, so failures can affect cryptography and DMA services.

The [local images](../validation/sps-drv-image-preflight.json) were checked against the current recovery pair. Only the SPS file changed in extracted contents. All 319 entries retained mode, ownership and extended attributes. AVB signature, descriptors and integrity tree passed. The recovery pair remains on the computer.

**No device writes or functional tests occurred.** The SMCInvoke trial is separate. If any installation changes the current pair, discard these trial images and prepare a new pair from the verified new baseline. SPS requires specific authorization for `vendor_dlkm_a` and `vbmeta_a`, TWRP checks and accessible recovery. Real consumer operations and suspend/resume still need testing after boot.

## Evidências e ferramentas / Evidence and tools

- [Fontes fixadas / Pinned sources](../references/nx809j-sps-drv-source-abi/sources.json) · [Reprodução / Reproduction](../validation/sps-drv-reproducibility.json)
- [Funções](../validation/sps-drv-rebuilt-functions.json) · [CRCs](../validation/sps-drv-signed-versions.json) · [KCFI](../validation/sps-drv-signed-kcfi.json) · [Runtime](../validation/sps-drv-signed-runtime.json) · [Certificado público](../certificates/coding-br-sps-drv-trial.pem)
- [Recompilação](../tools/rebuild_sps_drv_verified.sh) · [Sondagem](../tools/probe_sps_drv_preflight.py) · [Preparação de imagens](../tools/prepare_sps_drv_trial_image.py)
- [Verificação após boot](../tools/probe_sps_drv_device.py) · [Gravação TWRP](../tools/write_sps_drv_trial.sh) · [Restauração TWRP](../tools/restore_sps_drv_trial.sh)

A gravação e a restauração exigem argumentos explícitos de autorização e conferem hashes, slot, partições desmontadas e tamanhos. Os scripts não reiniciam o aparelho. / Write and restore scripts require explicit authorization arguments and check hashes, slot, unmounted partitions and sizes. They do not reboot the device.

~~~sh
KERNEL_SOURCE=/path/to/kernel-source KERNEL_OUT=/path/to/baseline/kernel-out \
SYMVERS=/path/to/baseline/providers.symvers STOCK=/path/to/sps_drv.ko \
TEST_PYTHON=/path/to/python3 OUT=/path/to/new-output \
bash tools/rebuild_sps_drv_verified.sh
~~~

A tabela de provedores deve vir de uma execução bem-sucedida de `build_source_diagnostic.py` com a referência `nx809j-sps-drv-source-abi` e o diretório dos módulos originais. O compilador exigido é Clang r536225. / Use the provider table from a successful source diagnostic with the pinned SPS reference and stock module directory. Use Clang r536225.

## Teste do consumidor / Consumer test

O [teste preparado](../tools/test_sps_qce_crypto.c) usa o dispositivo `/dev/qce` com chaves públicas de teste, sem chaves de hardware. Ele compara criptografia e descriptografia AES-128 e AES-256 com os blocos de exemplo do [FIPS 197, apêndice C](https://csrc.nist.gov/files/pubs/fips/197/final/docs/fips-197.pdf). São usados buffers de 16 e 4096 bytes. O teste exercita o caminho de `qcedev`; o sucesso sozinho não demonstra que cada transferência passou pelo SPS.

The [prepared test](../tools/test_sps_qce_crypto.c) uses `/dev/qce` with public test keys and no hardware keys. It compares AES-128 and AES-256 encryption and decryption against the FIPS 197 example blocks, using 16- and 4096-byte buffers. It exercises the `qcedev` path. Success alone does not prove that every transfer used SPS.

[Verificação local / Host verification](../validation/sps-qce-crypto-test.json) passou com simulador, sanitizadores, falhas injetadas e compilação cruzada ARM64. Os vetores também foram conferidos com OpenSSL. Nenhum binário foi enviado ao telefone. / Host mock, sanitizers, fault injection and ARM64 cross-build passed. No binary was sent to the phone.

~~~sh
ANDROID_CC=/path/to/aarch64-linux-android35-clang bash tools/test_sps_qce_crypto_host.sh
~~~

A execução no aparelho abre `/dev/qce` e solicita operações reais. Prepare e execute somente dentro do ensaio SPS especificamente autorizado. Confira também os registros do consumidor e de retomada. / Device execution opens `/dev/qce` and requests real operations. Run only within the specifically authorized SPS trial, and check consumer and resume logs separately.
