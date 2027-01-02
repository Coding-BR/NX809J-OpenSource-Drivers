# Resultado da montagem offline

## Saídas

- Kernel Linux 7.4.0-rc7-next-20261215-nx809j+, 1.778 módulos.
- UEFI Mu-Silicium compilado, imagem boot Android de 100.663.296 bytes. SHA256 desta execução: df83f4d1b59a302a36f864130b154e3d951c3ae7e6c2fd42229c04832a52a017.
- Fedora 45 Linux exclusivo com Larks, kernel e RPM do dispositivo locais. Os RPMs Larks vêm do COPR do projeto.
- Imagem Android sparse de userdata com 12 GiB lógicos. SHA256 desta execução: 1254ebb0f33e5062bfad0288e4e7907fb06540723395c12a5f81578d4b3637d3.

## Verificações

- A estrutura e o hash AVB da imagem UEFI foram verificados com avbtool. O algoritmo é NONE e não há autenticação de fabricante.
- RPMs do kernel, dispositivo, Larks, telefone e apps foram encontrados no banco RPM.
- Imagem EFI de fallback identificada como ARM64. Kernel e DTB da entrada de boot comparados com os arquivos do RPM.
- e2fsck concluiu sem erros. Todos os chunks sparse foram comparados com a imagem raw.
- A senha inicial foi comparada com o hash do usuário sem ser incluída no relatório.
- O cache hwdb inválido gerado na emulação foi removido para reconstrução no primeiro boot.

## Limitações

- O UEFI usou uma cópia local de uefi_a. Duas cópias locais tinham hashes diferentes. A correspondência com o firmware atualmente instalado não foi confirmada.
- O dtschema emitiu 90 diagnósticos no DTB. A compilação da topologia de áudio emitiu três avisos de sink indefinido.
- Alguns scriptlets Fedora emitiram avisos por falta de /proc ou limitações da emulação. As entradas de boot e os serviços foram finalizados offline.
- Não houve teste de boot ou de hardware. Firmware de rádio, Wi-Fi e outros componentes depende da importação prevista pelo projeto a partir das partições do aparelho.
- Nenhuma imagem foi gravada no telefone. A imagem userdata é Linux exclusivo e apagaria dados Android se gravada.
- Imagens, dumps e credenciais permanecem privados e fora deste repositório.
