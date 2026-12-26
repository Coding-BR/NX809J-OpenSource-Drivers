# zte_stats_info · Preparação do teste / Test preparation

> **Atualização / Update** O substituto está ativo e passou nas consultas PID/TGID. As notas abaixo registram a preparação anterior. / The replacement is live and passed PID/TGID queries. The notes below describe the earlier preparation. [Resultado / Result](zte-stats-info-deployment.md).

[Resultados e hashes / Results and hashes](../validation/zte-stats-info-image-preflight.json) · [Candidato assinado / Signed candidate](zte-stats-info-candidate.md)

## Português

**A imagem está preparada localmente. Nenhuma partição foi gravada.** O slot A estava ativo e o Android concluiu o boot. Os hashes dos backups correspondiam às partições lidas por USB.

Uma consulta temporária por Generic Netlink ao próprio processo respondeu com versão 10 e 352 bytes para PID e TGID. A consulta usou o driver original. O executável temporário foi removido do aparelho após o teste. O fonte está em [zte_stats_probe.c](../tools/zte_stats_probe.c).

A imagem de teste altera somente `lib/modules/zte_stats_info.ko`. Os outros 314 arquivos mantêm o conteúdo. Os 319 caminhos mantêm modo, UID, GID e atributos estendidos, incluindo rótulos SELinux. A árvore AVB e a assinatura de vbmeta passaram na verificação. Os 23 descritores alheios a vendor_dlkm, a chave de vbmeta e os parâmetros de rollback foram preservados. A imagem usa uma chave AVB local e não usa FEC.

### Arquivos locais

- `.build/stats-prepared/test/` contém o par de teste.
- `.build/stats-prepared/recovery/` contém o par anterior.
- Os hashes exatos estão no registro de validação. As imagens e as chaves privadas ficam fora do GitHub.

### Repetir a preparação offline

O script [prepare_stats_image.py](../tools/prepare_stats_image.py) exige os caminhos dos arquivos locais e os hashes esperados dos backups. Ele cria uma pasta nova, verifica a assinatura do módulo e confere conteúdo, metadados e AVB. Não acessa o aparelho.

```sh
python3 tools/prepare_stats_image.py \
  --previous-vendor "$BACKUP/vendor_dlkm.img" \
  --previous-vbmeta "$BACKUP/vbmeta.img" \
  --candidate "$SIGNED_MODULE" --avb-key "$AVB_KEY" \
  --avbtool "$AVBTOOL" --erofs-bin "$EROFS_BIN" \
  --expected-vendor-sha256 "$VENDOR_SHA256" \
  --expected-vbmeta-sha256 "$VBMETA_SHA256" \
  --output "$NEW_OUTPUT_DIRECTORY"
```

Os hashes de uma nova montagem podem variar com os horários dos arquivos. Use os hashes produzidos pela montagem específica. Para compilar a consulta com o NDK Android

```sh
"$NDK_LLVM/bin/aarch64-linux-android30-clang" -std=c11 -D_GNU_SOURCE \
  -Wall -Wextra -Werror -O2 -fPIE -pie tools/zte_stats_probe.c -o zte-stats-probe
```

### Próxima etapa

A substituição precisa de autorização específica para gravar `vendor_dlkm_a` e `vbmeta_a` pelo TWRP e reiniciar. Antes da gravação, conferir slot, estado de atualização/snapshot, mapeamentos, tamanhos, partições desmontadas e hashes dos backups. Verificar os hashes depois de cada escrita. Em caso de falha, restaurar o par anterior e verificar a restauração.

Após o boot, conferir estado `live`, hash e Build ID do candidato, repetir a consulta PID/TGID e verificar os logs do kernel. O módulo não possui rotina de saída. A recuperação deve permanecer disponível pelo TWRP. A equivalência integral ainda precisa de testes.

## English

**The image is prepared locally. No partitions were written.** Slot A was active and Android completed boot. Backup hashes matched the partitions read over USB.

A temporary Generic Netlink query of the calling process returned version 10 and 352 bytes for PID and TGID using the original driver. The temporary executable was removed afterward.

Only `lib/modules/zte_stats_info.ko` changed. The other 314 files retained their contents. All 319 paths retained mode, UID, GID and extended attributes, including SELinux labels. The AVB hashtree and vbmeta signature passed verification. The other 23 descriptors, vbmeta key and rollback settings were preserved. The image uses a local AVB key and no FEC.

The local test and recovery pairs are in the directories above. The preparation script takes explicit input paths and expected backup hashes, creates a new directory, and verifies the module signature, contents, metadata and AVB. It never accesses the device. Rebuilt image hashes may vary with file timestamps.

Replacing the driver requires specific authorization to write `vendor_dlkm_a` and `vbmeta_a` through TWRP and reboot. Recheck slot, update and snapshot state, mappings, sizes, unmounted partitions and backup hashes first. Verify each write, and restore and verify the previous pair if a write fails.

After boot, check the live module, hash and Build ID, repeat the PID/TGID query, and inspect kernel logs. The module has no exit routine. Keep TWRP recovery available. Full equivalence remains unproven.
