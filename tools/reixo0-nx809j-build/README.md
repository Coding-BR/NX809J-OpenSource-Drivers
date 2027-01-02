# Build local do NX809J

As fontes principais estão em `/work/project` no volume Docker `reixo0-nx809j-work`. O kernel está em `/work/project/linux`. O volume Linux preserva nomes e permissões do kernel. A cópia Windows nesta pasta contém o repositório principal e os scripts locais.

As revisões usadas são [nx809j-mainline](https://github.com/Reixo0/nx809j-mainline/commit/0be2ddfc1aea12bba585905bdf27cabe07d1cf54) e [linux](https://github.com/Reixo0/linux/commit/c41a718f829c3ed2fcb4f705010d0b721352419a). A branch do kernel é `nx809j-next1215`. Os patches já estão aplicados nessa revisão.

## Reproduzir em outro volume

Execute no PowerShell nesta pasta `local-build`.

```powershell
docker build -t nx809j-reixo-builder .
docker volume create reixo0-nx809j-work
docker run --rm -v reixo0-nx809j-work:/work -v "${PWD}:/scripts:ro" nx809j-reixo-builder bash /scripts/prepare-sources.sh
docker run --name reixo0-nx809j-kernel-build --cpuset-cpus 0-7 --memory 10g -v reixo0-nx809j-work:/work -v "${PWD}:/scripts:ro" nx809j-reixo-builder bash /scripts/build-kernel.sh
```

Use nomes de volume e contêiner novos se já existirem. O script interrompe se encontrar uma saída anterior. O BusyBox ARM64 estático é obtido do Alpine e conferido por SHA256.

Para retomar uma compilação interrompida com `out/kernel/.config` existente, execute o contêiner com `-e RESUME=1`. O Make reutiliza os objetos já compilados.

## Consultar o build atual

```powershell
docker logs -f reixo0-nx809j-kernel-build
docker inspect reixo0-nx809j-kernel-build --format '{{.State.Status}} {{.State.ExitCode}}'
docker run --rm -v reixo0-nx809j-work:/work:ro ubuntu:24.04 cat /work/logs/kernel-build.status
```

A saída esperada está em `/work/project/out/kernel` e `/work/project/out/modules`. O log fica em `/work/logs/kernel-build.log`. O build usa os scripts originais e não grava no telefone.

## Limites da etapa

A compilação do kernel não gera uma instalação completa. A imagem Fedora exige ambiente ARM64, pacotes do projeto e UEFI conforme o README original. O firmware deve vir do próprio aparelho. O manual exige a base REDMAGICOS 11.0.18 e os pré-requisitos de boot descritos pelo autor. Nenhuma imagem foi instalada neste trabalho.
