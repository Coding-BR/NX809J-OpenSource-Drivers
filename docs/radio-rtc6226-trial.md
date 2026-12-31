# RTC6226 · ensaio no aparelho / device trial

## Português

O candidato [radio-i2c-rtc6226-qca](radio-rtc6226-source-abi.md) foi instalado com autorização pelo TWRP. O Android iniciou, e o hash do arquivo, o Build ID e o registro I²C foram confirmados. **A recepção FM continua sem validação física.** A assinatura de teste identifica o certificado [Coding-BR](../certificates/coding-br-radio-rtc6226-trial.pem). Ela não estabelece a autoria do driver original. O carregamento foi observado neste boot, sem comprovar uma cadeia de confiança de produção.

A comparação encontrou 53/53 corpos de função iguais, 78 CRCs de importação iguais, 43/43 prefixos KCFI iguais e correspondência das seções e relocações examinadas. Duas compilações independentes produziram o mesmo SHA-256. O arquivo assinado difere do original por assinatura e metadados de compilação. A equivalência física completa permanece sem comprovação.

[Resultado no aparelho](../validation/radio-rtc6226-device-result.json) · [Assinatura e limites](../validation/radio-rtc6226-signed-trial.json) · [Runtime](../validation/radio-rtc6226-signed-runtime.json) · [Funções](../validation/radio-rtc6226-signed-functions.json) · [KCFI](../validation/radio-rtc6226-signed-kcfi.json) · [Imagens e hashes](../validation/radio-rtc6226-image-preflight.json)

Antes e depois do ensaio, o módulo estava carregado e o driver I²C registrado, com zero dispositivos vinculados. O boot comprovou identidade e registro. Não foi observado um dispositivo vinculado. A recepção de FM e a suspensão e retomada permanecem pendentes.

### Preparação e recuperação

As imagens locais foram reconstruídas a partir do par ativo, preservando os demais arquivos e metadados EROFS. A assinatura AVB, a árvore de hashes e os 23 descritores não alterados foram verificados. O par anterior está em `images/recovery` na pasta local de ensaio e o novo em `images/test`.

Antes de gravar, é necessária autorização específica para reiniciar no TWRP, gravar `vendor_dlkm_a` e `vbmeta_a`, reiniciar e restaurar o par anterior se falhar. Confirme o acesso ao TWRP e os hashes e tamanhos dos dois pares. Os scripts [de gravação](../tools/write_radio_rtc6226_trial.sh) e [de restauração](../tools/restore_radio_rtc6226_trial.sh) verificam as condições antes de escrever e não reiniciam o aparelho.

No TWRP, com autorização e após conferir a recuperação, os arquivos devem estar em `/tmp/nx809j-radio-rtc6226-be6d9acf` com os nomes `test-vendor_dlkm.img`, `test-vbmeta.img`, `recovery-vendor_dlkm.img` e `recovery-vbmeta.img`. Envie também os dois scripts para a mesma pasta. O script de gravação confere as partições e restaura o par anterior se uma gravação falhar. Se o Android não iniciar, volte ao TWRP e execute o script de restauração após conferir o estado. Não reinicie se a verificação falhar.

Após o boot, [a coleta somente de leitura](../tools/probe_radio_rtc6226_device.py) verifica o hash, Build ID e registro do driver. O modo `--baseline` verifica o estado anterior. O teste físico exige hardware vinculado e recepção de uma estação.

### Recompilação offline

O [script de revisão](../tools/build_radio_rtc6226_review.sh) usa `KERNEL_SOURCE`, `KERNEL_OUT`, `PROVIDERS`, `STOCK`, `OUT` e opcionalmente `TEST_PYTHON`. Requer o Clang Android correspondente e os provedores gerados da fonte. Não acessa o telefone. A [preparação das imagens](../tools/prepare_radio_rtc6226_trial_image.py) exige a chave AVB local correspondente ao par de ensaio. Chaves privadas não são publicadas.

## English

The candidate was installed with authorization through TWRP. Android booted, and the file hash, Build ID and I²C registration were confirmed. All 53 function bodies, 78 import CRCs and 43 identifiable KCFI prefixes match. Two independent builds produced the same SHA-256. The signed file differs from stock in signature and build metadata. Physical equivalence remains unproven.

The original module was live and its I²C driver registered, with no bound devices observed. The successful boot established identity and registration only. FM reception and suspend/resume remain unverified.

The previous pair remains backed up locally. The recovery and test image pairs passed the EROFS and AVB checks described above. The authorized trial confirmed TWRP access and the recovery hashes before writing either partition. The linked scripts check hashes and partition conditions. If Android fails to boot, return to TWRP and restore the verified previous pair.
