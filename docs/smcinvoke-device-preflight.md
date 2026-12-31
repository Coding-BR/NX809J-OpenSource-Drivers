# SMCInvoke · ensaio e recuperação / trial and recovery

## Português

A [reconstrução](smcinvoke-source-review.md) passou em 103/103 funções brutas, 82/82 CRCs de importação, 2/2 de exportação e 88 prefixos KCFI comparados. A cópia Coding-BR passou na verificação CMS. A comparação normalizada documenta as diferenças de linhas das etiquetas de alocação.

O [ensaio autorizado](../validation/smcinvoke-device-result.json) gravou somente vendor_dlkm_a e vbmeta_a. O Android iniciou e o arquivo em vendor_dlkm tinha o hash da candidata. O Build ID em execução permaneceu 206359b6e1a2366a9f9c2d05fb93e23999d16d0a, enquanto a candidata tem 3a50f011e2391b1a243e54a5502de02f84980230. O par SPS foi restaurado pelo TWRP e a sondagem posterior passou.

A imagem vendor_boot contém outra cópia original em lib/modules/smcinvoke_dlkm.ko. Seu hash e Build ID coincidem com o original em execução. A lista modules.load também contém duas entradas para o módulo. O carregamento antecipado pelo ramdisk é compatível com a observação. A [auditoria do ramdisk](../validation/vendor-boot-module-overlaps.json) encontrou 224 nomes também presentes no inventário de vendor_dlkm. SMCInvoke está nas linhas 112 e 113 de modules.load. O ensaio não comprovou execução da candidata ou chamadas ao ambiente seguro.

O [novo preparo local](../validation/smcinvoke-boot-preflight.json) substitui a cópia no ramdisk e em vendor_dlkm. A imagem v4 de um único ramdisk foi recomposta, preservando DTB, bootconfig e os demais arquivos. A assinatura do vbmeta, a chave e os índices de rollback foram conferidos, assim como os descritores restantes e os hashes das imagens. As imagens e a recuperação ficam fora do Git.

**Nenhuma gravação de vendor_boot foi autorizada ou realizada.** A próxima tentativa exigiria autorização específica para vendor_boot_a, vendor_dlkm_a e vbmeta_a. A alteração pode impedir boot e acesso ao TWRP. A partição recovery_a contém TWRP, mas seu cabeçalho tem kernel de tamanho zero. A independência da recuperação em relação a vendor_boot não foi comprovada. O acesso ao bootloader e um caminho de recuperação alternativo precisam ser verificados antes de considerar uma gravação. Câmera, vídeo protegido, serviços seguros e retomada ainda exigem testes físicos.

## English

The [reconstruction](smcinvoke-source-review.md) passed 103/103 raw functions, 82/82 import CRCs, 2/2 export CRCs and 88 compared KCFI prefixes. The Coding-BR copy passed CMS verification. Normalized comparison documents allocation-tag line differences.

The [authorized trial](../validation/smcinvoke-device-result.json) wrote only vendor_dlkm_a and vbmeta_a. Android booted and the vendor_dlkm file matched the candidate hash. The running Build ID remained 206359b6e1a2366a9f9c2d05fb93e23999d16d0a. The candidate ID is 3a50f011e2391b1a243e54a5502de02f84980230. The SPS pair was restored in TWRP and the subsequent probe passed.

The vendor_boot image contains a second stock copy at lib/modules/smcinvoke_dlkm.ko. Its hash and Build ID match the running original. The modules.load list contains two entries for the module. Early ramdisk loading is consistent with the observation. The [ramdisk audit](../validation/vendor-boot-module-overlaps.json) found 224 names also in the vendor_dlkm inventory. SMCInvoke appears on lines 112 and 113 of modules.load. Candidate execution and secure-world calls were not established.

The [new local preparation](../validation/smcinvoke-boot-preflight.json) replaces the ramdisk and vendor_dlkm copies. The single-ramdisk v4 image was rebuilt with DTB, bootconfig and other files preserved. The vbmeta signature, key, rollback indexes, remaining descriptors and image hashes were checked. Images and recovery copies remain outside Git.

**No vendor_boot write was authorized or performed.** A further trial would require specific authorization for vendor_boot_a, vendor_dlkm_a and vbmeta_a. A failure could prevent boot and TWRP access. recovery_a contains TWRP but its header has a zero-size kernel. Recovery independence from vendor_boot remains unproven. Bootloader access and an alternative recovery path need verification before a write is considered. Camera, protected video, secure services and resume still require physical tests.

## Preparação local / Local preparation

[Layout AOSP](../references/aosp-vendor-boot/sources.json) · [Leitor de ramdisk](../tools/vendor_boot_ramdisk.py) · [Preparo](../tools/prepare_smcinvoke_boot_trial.py)

```sh
python3 tools/prepare_smcinvoke_boot_trial.py \
  --vendor-boot /path/vendor_boot.img --baseline-vendor /path/sps/vendor_dlkm.img \
  --baseline-vbmeta /path/sps/vbmeta.img --trial-vendor /path/trial/vendor_dlkm.img \
  --trial-vbmeta /path/trial/vbmeta.img --candidate /path/signed-smcinvoke.ko \
  --avbtool /path/avbtool.py --avb-key /private/matching-test-key.pem \
  --output /path/new-directory
```

O script não acessa o telefone. / The script does not access the phone.
