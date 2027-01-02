# Build local Denial para NX809J

Os scripts compilam e verificam arquivos em Docker. Nenhum deles acessa ou grava o telefone. As imagens em `diagnostics/boot-candidate` são experimentais e não devem ser instaladas.

## Kernel

Execute no PowerShell a partir desta pasta `build`.

```powershell
docker build -t denial-nx809j-builder:local .
docker run --rm -v denial-perpetua-v74:/src -v "${PWD}:/scripts:ro" denial-nx809j-builder:local bash /scripts/prepare-sources.sh
docker run -d --name denial-nx809j-kernel-v74 --cpus 12 --memory 12g -e BUILD_JOBS=8 -v denial-perpetua-v74:/src:ro -v denial-nx809j-build-v74:/out -v "${PWD}:/scripts:ro" denial-nx809j-builder:local bash /scripts/build-kernel.sh
docker logs -f denial-nx809j-kernel-v74
```

O volume de saída deve estar vazio para uma nova release. A pasta `release-nx809j` contém Image, DTB, configuração, mapa, módulos e hashes relativos. O script executa `devices/check`. Sem `dtschema`, essa verificação pula a validação dos bindings. A execução adicional registrada em `results/kernel-v74` usou `dtschema` 2026.12 e encontrou 12 divergências.

## Espaço de usuário

O ambiente Arch prepara o sysroot ARM64 e compila o Denial. A primeira execução baixa muitas fontes do Flutter e pode levar bastante tempo e espaço.

```powershell
docker run --name denial-userspace-prep-v74 --cpus 8 --memory 10g -v denial-perpetua-v74:/src:ro -v denial-userspace-v74:/work -v "${PWD}:/scripts:ro" archlinux:base bash /scripts/prepare-userspace.sh
docker start denial-userspace-prep-v74
docker logs -f denial-userspace-prep-v74
```

O segundo início executa `build-userspace.sh` depois de encontrar o marcador de sysroot concluído. O resultado e o código de saída ficam em `/work/logs`.

## Referências de boot

`prepare-boot-tools.sh` baixa ferramentas AOSP em `/tools`. `extract-boot-reference.py` extrai o EROFS de uma imagem publicada local. `assemble-boot-candidate.sh` combina o kernel local com o firmware e o cabeçalho dessa referência. `assemble-initboot-candidate.sh` compila o init_boot com os binários de ferramentas disponíveis no vault indicado. A origem desses binários deve ser registrada. `prepare-init-tools.sh` e `build-init-tools.sh` permitem tentar compilá-los das fontes.

Para compilar as ferramentas ARM64, construa a imagem base e a imagem `Dockerfile.initboot`, prepare o volume de fontes com `prepare-init-tools.sh` e monte-o em `/sources` no build. Monte um volume de saída em `/built`. O build desativa autenticação por senha no Dropbear e aceleração SHA e o applet TC no BusyBox. A ligação estática do Dropbear emitiu avisos sobre NSS da glibc.

Para usar as ferramentas locais na montagem experimental de init_boot, monte o volume de saída em `/built`, defina `PHONEWAVE_INIT_VAULT=/built` e indique `CANDIDATE_DIR`. Esse diretório deve conter `NOT-FLASHABLE.txt`. A montagem usa os volumes de fontes, ferramentas AOSP e saída descritos no script.

A validação dos bindings usa a imagem `Dockerfile.dtschema` e o script `check-dt-schema.sh`, com os volumes em `/src` e `/out`.

Os scripts de montagem esperam os volumes e caminhos indicados nos comentários e no código. O resultado da checagem AVB confirma a estrutura e o hash, sem comprovar aceitação pelo bootloader, firmware ou funcionamento físico. Nenhum arquivo de firmware ou imagem de partição é publicado com estes scripts.
