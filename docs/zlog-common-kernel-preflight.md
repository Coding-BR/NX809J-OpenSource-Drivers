# zlog_common · Preparação para teste no kernel / Real-kernel test preparation

> **Atualização / Update** · O substituto está ativo e passou pela sonda funcional. / The replacement is live and passed the smoke test. [Resultado atual / Current result](zlog-common-deployment.md). As notas abaixo registram a etapa anterior. / The notes below describe the earlier stage.

[Registro / Record](../validation/zlog-common-image-preflight.json) · [Verificação do original / Stock check](../validation/zlog-common-stock-device-check.json) · [Certificado público / Public certificate](../validation/certificates/coding-br-zlog-common.pem) · [Emulação / Emulation](zlog-common-lifecycle-emulation.md)

## Português

**As imagens estão preparadas localmente. O candidato ainda não foi instalado ou executado no kernel do aparelho.** A autorização para preparar o teste não incluiu a gravação das partições.

### Recuperação conferida

O NX809J iniciou no slot A com Android userdebug. Foi reiniciado no TWRP 3.7.1_16-ZTE-SM88XX, com acesso root. No TWRP, os alvos estavam desmontados e os dispositivos de bloco informavam acesso de escrita. Os tamanhos e SHA-256 coincidiram com os backups locais. O aparelho voltou ao Android, concluiu o boot e manteve o módulo original ativo. Não houve gravação de partições. A restauração foi verificada por leitura e comparação dos backups, sem ensaio de escrita.

Os arquivos locais ficam em `.build/zlog-common-image/`. A pasta `recovery/` contém o par anterior e `test/` contém o par experimental. Os hashes e tamanhos estão no registro vinculado acima. Imagens e chaves privadas não são publicadas.

### Candidato preparado

O módulo foi assinado com uma chave local cujo certificado público identifica Coding-BR. A assinatura CMS foi verificada. O certificado é autoassinado e não estabelece confiança OEM. A aceitação pelo kernel ainda precisa ser testada.

A imagem contém somente a substituição de `lib/modules/zlog_common.ko`. Foram comparados os arquivos extraídos e os metadados de 319 caminhos. A árvore de integridade e a assinatura de `vbmeta` passaram na verificação local. Os outros 23 descritores foram preservados. A chave AVB local e as configurações de rollback foram mantidas. A imagem de teste não possui FEC.

### Teste funcional preparado

O módulo de teste separado em `tests/kernel/zlog_smoke/` foi compilado para ARM64 e assinado localmente. Ele registra um cliente exclusivo, verifica registro duplicado, grava uma mensagem, reinicia o buffer e remove o cliente. Não dispara notificações nem lê a fila compartilhada. Os quatro CRCs importados de `zlog_common` coincidem com a ponte. O módulo de teste ainda não foi carregado. A compilação usa uma tabela diagnóstica de símbolos e não dispõe de BTF completo.

A execução desse teste também altera temporariamente o estado do kernel e exige autorização específica. Seu sucesso cobre apenas os caminhos indicados. Notificações, concorrência real e comportamento integral dos sete consumidores continuam pendentes.

### Verificações sem escrita

Com ADB disponível, execute na raiz do repositório. Informe `--adb` se o executável não estiver no PATH.

~~~sh
python3 tools/verify_zlog_common_device.py --expected stock --partition-hashes
~~~

Após uma eventual instalação autorizada, use `--expected candidate` para verificar o arquivo, a identidade em execução, os dependentes e os hashes das partições. A checagem é somente leitura. Ela não comprova funcionamento integral.

Para recriar as imagens, use `tools/prepare_zlog_common_image.py --help`. O utilitário exige os hashes do par anterior, o módulo assinado correspondente ao payload registrado, a chave AVB local, `avbtool` e as ferramentas EROFS. Use um diretório de saída novo. Para compilar o teste, veja `tools/build_zlog_smoke.sh`. As chaves privadas permanecem fora do repositório.

### Ordem proposta para uma instalação autorizada

1. Conferir novamente modelo, slot, estado de atualização/snapshot, tamanhos, mapeamentos, montagem e hashes no TWRP. Interromper se houver divergência.
2. Preservar o par de recuperação correspondente ao estado atual. Confirmar acesso físico ao TWRP antes de gravar.
3. Gravar somente `vendor_dlkm_a` e `vbmeta_a` com o par de teste, verificando cada hash. Se houver falha, permanecer no TWRP, restaurar o par anterior e conferir ambos os hashes antes de reiniciar.
4. Após o boot, executar a checagem de identidade e verificar a saúde dos consumidores. Se o Android não iniciar, retornar ao TWRP e restaurar o par anterior.
5. Somente com autorização para carregar o teste funcional, executar a sonda e conferir o resultado. Não carregar o candidato em paralelo com o original. O original possui dependentes ativos e não oferece saída de módulo.

## English

**The image pair is prepared locally. The candidate has not been installed or executed in the phone's kernel.** Preparation did not include authorization to write partitions.

The NX809J booted Android on slot A. TWRP 3.7.1_16-ZTE-SM88XX was reached with root access. The targets were unmounted, reported writable, and matched the local recovery images by size and SHA-256. Android subsequently booted with the stock module live. No partition was written. Recovery was verified by reading and comparing backups, and restoration was not exercised by writing.

The local `.build/zlog-common-image/` directory contains the previous pair under `recovery/` and the experimental pair under `test/`. Only the target module changed in the extracted filesystem. Metadata for 319 paths, the hashtree, the vbmeta signature and 23 unchanged descriptors were verified. The test uses the existing local AVB key and has no FEC. The self-signed Coding-BR module signature was verified locally. Kernel acceptance remains unknown.

A separate ARM64 smoke-test module was built and signed. It exercises registration, duplicate registration, recording, reset and removal for a private client. It does not notify consumers or read the shared queue. The four imported zlog CRCs match the bridge. The smoke test has not been loaded and requires specific authorization. It uses diagnostic symbols and lacks full BTF.

The read-only command above checks the stock state. After a specifically authorized installation, select `--expected candidate`. A controlled installation would recheck the current TWRP mappings and backups, write only the matching slot-A image pair, verify both hashes before reboot, and restore the previous pair in TWRP if needed. Kernel behavior and full compatibility remain unproven.
