# Build local do NX809J

As fontes principais estÃ£o em `/work/project` no volume Docker `reixo0-nx809j-work`. O kernel estÃ¡ em `/work/project/linux`. O volume Linux preserva nomes e permissÃµes do kernel. A cÃ³pia Windows nesta pasta contÃ©m o repositÃ³rio principal e os scripts locais.

As revisÃµes usadas sÃ£o [nx809j-mainline](https://github.com/Reixo0/nx809j-mainline/commit/0be2ddfc1aea12bba585905bdf27cabe07d1cf54) e [linux](https://github.com/Reixo0/linux/commit/c41a718f829c3ed2fcb4f705010d0b721352419a). A branch do kernel Ã© `nx809j-next1215`. Os patches jÃ¡ estÃ£o aplicados nessa revisÃ£o.

## Reproduzir em outro volume

Execute no PowerShell nesta pasta `local-build`.

```powershell
docker build -t nx809j-reixo-builder .
docker volume create reixo0-nx809j-work
docker run --rm -v reixo0-nx809j-work:/work -v "${PWD}:/scripts:ro" nx809j-reixo-builder bash /scripts/prepare-sources.sh
docker run --name reixo0-nx809j-kernel-build --cpuset-cpus 0-7 --memory 10g -v reixo0-nx809j-work:/work -v "${PWD}:/scripts:ro" nx809j-reixo-builder bash /scripts/build-kernel.sh
```

Use nomes de volume e contÃªiner novos se jÃ¡ existirem. O script interrompe se encontrar uma saÃ­da anterior. O BusyBox ARM64 estÃ¡tico Ã© obtido do Alpine e conferido por SHA256.

Para retomar uma compilaÃ§Ã£o interrompida com `out/kernel/.config` existente, execute o contÃªiner com `-e RESUME=1`. O Make reutiliza os objetos jÃ¡ compilados.

## Consultar o build atual

```powershell
docker logs -f reixo0-nx809j-kernel-build
docker inspect reixo0-nx809j-kernel-build --format '{{.State.Status}} {{.State.ExitCode}}'
docker run --rm -v reixo0-nx809j-work:/work:ro ubuntu:24.04 cat /work/logs/kernel-build.status
```

A saÃ­da esperada estÃ¡ em `/work/project/out/kernel` e `/work/project/out/modules`. O log fica em `/work/logs/kernel-build.log`. O build usa os scripts originais e nÃ£o grava no telefone.

Depois de o build terminar com cÃ³digo 0, execute a verificaÃ§Ã£o offline a partir de `local-build`.

```powershell
docker run --rm -v reixo0-nx809j-work:/work -v "${PWD}:/scripts:ro" nx809j-reixo-builder bash /scripts/verify-kernel.sh
```

Ela confere a imagem comprimida, o identificador do DTB, a versÃ£o de cada mÃ³dulo e os hashes. O relatÃ³rio fica em `/work/reports/kernel-v1`.

## ValidaÃ§Ã£o de bindings e exportaÃ§Ã£o

`Dockerfile.dtschema` fixa o dtschema 2026.12. O script `validate-dt.sh` valida o DTB do NX809J e guarda os diagnÃ³sticos. Uma saÃ­da vazia do validador Ã© necessÃ¡ria para o script indicar sucesso.

`export-kernel.sh` exporta os artefatos offline para um diretÃ³rio montado em `/export`. O arquivo gerado contÃ©m Image, DTB, configuraÃ§Ã£o e mÃ³dulos. Ele nÃ£o Ã© uma imagem de boot instalÃ¡vel.

## Resultado da execuÃ§Ã£o local

- Kernel `7.4.0-rc7-next-20261215-nx809j+`, compilado com os scripts originais.
- 1.778 mÃ³dulos tiveram o `vermagic` conferido contra a versÃ£o do kernel.
- A imagem comprimida corresponde Ã  imagem descomprimida e o DTB declara `nubia,nx809j`.
- O dtschema 2026.12 emitiu 90 diagnÃ³sticos, incluindo avisos repetidos para nÃ³s e schemas. O processo `dt-validate` retornou 0 mesmo com diagnÃ³sticos. A revisÃ£o continua pendente.
- O arquivo local `artifacts/nx809j-kernel-offline.tar.gz` tem SHA256 `869899ccbae3aad9b944d6bdb50b4a03579392520b3d46abb32941ab7c14361b`. Ele contÃ©m artefatos intermediÃ¡rios e nÃ£o deve ser gravado no telefone.
- Os 1.782 arquivos de kernel e mÃ³dulos no arquivo exportado foram conferidos contra os hashes. Para repetir, execute `python local-build/verify-archive.py artifacts/nx809j-kernel-offline.tar.gz` na pasta principal.

Os relatÃ³rios estÃ£o em `results/kernel-v1`. Os caminhos nos arquivos SHA256 sÃ£o relativos a `/work/project` no volume Docker. A validaÃ§Ã£o fÃ­sica e a instalaÃ§Ã£o continuam pendentes.

## Limites da etapa

A compilaÃ§Ã£o do kernel nÃ£o gera uma instalaÃ§Ã£o completa. A imagem Fedora exige ambiente ARM64, pacotes do projeto e UEFI conforme o README original. O firmware deve vir do prÃ³prio aparelho. O manual exige a base REDMAGICOS 11.0.18 e os prÃ©-requisitos de boot descritos pelo autor. Nenhuma imagem foi instalada neste trabalho.

## Montagem offline do UEFI e do Fedora

O UEFI usa o cÃ³digo do port NX809J e binÃ¡rios de firmware da partiÃ§Ã£o `uefi_a` do prÃ³prio aparelho. O firmware e as imagens geradas ficam fora do Git. A imagem Fedora Ã© Linux exclusivo e seu `userdata` substituiria os dados Android se fosse gravado. Nenhum script desta pasta grava no telefone.

As revisÃµes adicionais sÃ£o [mu-silicium-nx809j](https://github.com/Reixo0/mu-silicium-nx809j/commit/637903a6f6fe7945de43e8c79c7c8370901467ac), [Mu-Silicium](https://github.com/Project-Silicium/Mu-Silicium/commit/64867477767c944dc39b3869a013a4ea89ccaf75), [AudioReach topology](https://github.com/infiniti-mainline/audioreach-topology/commit/15fd4b67df44e413e03b10226ca2d7c0c1fed0c2) e [AOSP AVB](https://android.googlesource.com/platform/external/avb/+/761178607206f4cb2af79ed9eec52d8cbd814adb). As dependÃªncias externas EDK2 sÃ£o restauradas pelo mecanismo do Mu-Silicium.

Em uma pasta `local-build` com os volumes e imagens novos, depois da compilaÃ§Ã£o do kernel:

```powershell
docker build -f Dockerfile.assembly -t nx809j-reixo-assembly .
docker build --platform linux/arm64/v8 -f Dockerfile.fedora -t nx809j-reixo-fedora .
docker run --rm -v reixo0-nx809j-work:/work -v "${PWD}:/scripts:ro" nx809j-reixo-assembly bash /scripts/prepare-assembly-sources.sh
docker run --rm -v reixo0-nx809j-work:/work -v "${PWD}:/scripts:ro" nx809j-reixo-assembly bash /scripts/build-rpms.sh
```

ForneÃ§a a cÃ³pia privada de `uefi_a.img` em `/work/private-inputs/uefi_a.img` no volume. NÃ£o publique dumps, senhas ou imagens. EntÃ£o execute

```powershell
docker run --rm -v reixo0-nx809j-work:/work -v "${PWD}:/scripts:ro" nx809j-reixo-assembly bash /scripts/build-uefi.sh
docker run --rm --platform linux/arm64/v8 -v reixo0-nx809j-work:/work -v "${PWD}:/scripts:ro" nx809j-reixo-fedora bash /scripts/build-fedora.sh
docker run --rm -v reixo0-nx809j-work:/work -v "${PWD}:/scripts:ro" nx809j-reixo-assembly bash /scripts/finalize-fedora.sh
docker run --rm -v reixo0-nx809j-work:/work:ro -v "${PWD}:/scripts:ro" nx809j-reixo-assembly bash /scripts/verify-assembly.sh
```

O script UEFI registra em `/work/logs` os ajustes locais para o caminho OpenSSL obsoleto e a mudanÃ§a das regras FDF no Mu-Silicium. A regra binÃ¡ria histÃ³rica foi restaurada a partir do projeto Mu. Os ajustes sÃ£o especÃ­ficos das revisÃµes fixadas e precisam de revisÃ£o ao atualizar. O AVB gerado usa algoritmo NONE, portanto a verificaÃ§Ã£o de hash nÃ£o comprova assinatura do fabricante nem compatibilidade de boot.

Os RPMs do kernel e do dispositivo sÃ£o locais. Os pacotes Larks e suas dependÃªncias vÃªm do COPR do projeto, com verificaÃ§Ã£o GPG. O script Fedora cria uma senha aleatÃ³ria para `alarm` em `/work/private-inputs/fedora-initial-password.txt`. O SSH fica desativado inicialmente. Guarde a senha em local privado. O build usa emulaÃ§Ã£o ARM64 e pode demorar vÃ¡rios minutos.

O UEFI sai em `/work/project/uefi/mu-silicium-nx809j/out/Mu-nx809j.img`. A imagem Fedora sai em `/work/fedora-build/userdata-UNVERIFIED.img`. Verifique a estrutura sparse com `python verify-sparse.py caminho-da-imagem`. A estrutura e os hashes nÃ£o validam a inicializaÃ§Ã£o no aparelho. Consulte tambÃ©m os diagnÃ³sticos de DT e de Ã¡udio antes de considerar qualquer instalaÃ§Ã£o.
A montagem Fedora tem duas etapas. O contêiner ARM64 instala os RPMs e o contêiner nativo finaliza o boot, os serviços e a imagem ext4. A emulação apresentou erros em chamadas de sistema do systemd. A finalização cria as entradas do kernel a partir dos arquivos instalados e deixa o systemd reconstruir o hwdb no primeiro boot. A verificação compara o sparse com a imagem raw e confere a senha sem registrá-la no log.

O script de instalação de pacotes foi executado sem montar `/proc` e `/dev` no rootfs. Alguns scriptlets emitiram avisos de catálogo e hwdb. O cache inválido de hwdb foi removido e a entrada de boot foi criada na etapa nativa. A execução no aparelho continua sem validação.

Os arquivos de teste gerados neste ambiente estão em `../artifacts/` na cópia Windows. A senha inicial desta execução está em uma pasta privada separada, `NX809J-Reixo0-Secrets`, fora do repositório. A imagem anterior a esta finalização não deve ser usada.
