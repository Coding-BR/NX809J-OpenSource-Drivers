# Repetidor eUSB2 · Ensaio preparado / Prepared trial

## Português

A candidata está assinada localmente com o certificado público Coding-BR. O telefone continua usando o módulo original. A [pré-verificação](../validation/repeater-eusb2-image-preflight.json) conferiu assinatura, hashtree, 319 caminhos com metadados iguais e 23 descritores AVB inalterados. Somente o conteúdo do módulo alvo mudou. Os hashes de recuperação correspondem às partições lidas no aparelho.

**Risco de recuperação por USB.** Este driver participa da conexão USB. Uma falha pode interromper o ADB e exigir entrada física no TWRP. Antes de gravar, é necessário copiar o par de recuperação e o script para `/data/local/tmp/nx809j-repeater-eusb2-5303dc40`, reiniciar no TWRP e confirmar que o armazenamento está montado e os arquivos podem ser lidos e conferidos. Se isso falhar, não gravar. O backup deve continuar acessível pelo terminal do TWRP sem depender do USB. Em caso de perda de ADB, a restauração exige entrar no TWRP pelos botões, montar os dados e executar o script `restore.sh` pelo terminal. O script exige os hashes esperados e mantém o aparelho no TWRP em caso de erro.

O teste autorizado separadamente grava apenas `vendor_dlkm_a` e `vbmeta_a`. O vínculo e o Build ID podem ser verificados após o boot. A conexão USB e a carga precisam de verificação física. Os arquivos locais ficam em `.build/repeater-eusb2-prepared/` e `.build/repeater-eusb2-signed-trial/`. A chave privada não é publicada.

## English

The candidate is locally signed with the public Coding-BR certificate. The phone still uses the original module. Preflight verified the signature, hashtree, 319 unchanged metadata paths and 23 unchanged AVB descriptors. Only the target module content changed. Recovery hashes match the partitions read on the phone.

**USB recovery risk.** This driver participates in the USB connection. Failure can interrupt ADB and require physical entry into TWRP. Before writing, stage the recovery pair and script under `/data/local/tmp/nx809j-repeater-eusb2-5303dc40`, reboot into TWRP and verify that storage is mounted and the files are readable and intact. Abort if this fails. Recovery must remain accessible from the TWRP terminal without USB. If ADB is lost, enter TWRP using the physical buttons, mount data and run `restore.sh` in the terminal. The script checks expected hashes and stays in TWRP on error.

A separately authorized trial writes only `vendor_dlkm_a` and `vbmeta_a`. Boot identity and binding can be checked afterward. USB connectivity and charging require physical verification. The private key remains local.

## Evidências / Evidence

[Revisão / Review](repeater-eusb2-review.md) · [Assinatura / Signature](../validation/repeater-eusb2-signed-trial.json) · [Imagens / Images](../validation/repeater-eusb2-image-preflight.json) · [Preparação / Preparation](../tools/prepare_repeater_eusb2_trial_image.py) · [Gravação / Write](../tools/write_repeater_eusb2_trial.sh) · [Restauração / Recovery](../tools/restore_repeater_eusb2_trial.sh) · [Leitura / Read-only probe](../tools/probe_repeater_eusb2_device.py)


## 2026-12-30 · Ensaio interrompido antes da gravação / Trial aborted before writing

O TWRP 3.7.1_16-ZTE-SM88XX retornou `Failed to mount '/data' (Invalid argument)`. Os arquivos preparados no armazenamento do Android não ficaram acessíveis no TWRP. A condição de recuperação não foi atendida. Nenhuma partição foi gravada. O Android voltou com o módulo original ativo e vinculado e os hashes anteriores conferidos. Os arquivos temporários foram removidos após verificação. O backup local permanece disponível. [Resultado](../validation/repeater-eusb2-aborted-trial.json).

TWRP could not mount encrypted data. The recovery files staged in Android were inaccessible in TWRP, so the partition write was skipped. Android returned with the original module active and bound, and the prior partition hashes matched. Verified temporary files were removed. Local recovery images remain available.

A verificação local das imagens e dos hashes nos dois scripts pode ser repetida com `tools/verify_trial_guard_hashes.py`. Ela não comprova a montagem do armazenamento no TWRP. / Local guard verification does not establish TWRP storage access.
