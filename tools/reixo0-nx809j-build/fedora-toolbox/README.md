# Fedora / Silicium no NX809J pelo ZTE Toolbox

O menu 22 usa Super Fastboot, conforme o método de instalação do projeto
Reixo0/nx809j-mainline. O fluxo EDL experimental anterior foi retirado do
menu após o alvo responder "Tool doesn't come from ZTE".

## Antes de instalar

- REDMAGIC 11 Pro NX809J, bootloader realmente desbloqueado.
- Base REDMAGICOS 11.0.18 UN/GB conforme o projeto.
- Backup externo dos dados e caminho de recuperação comprovado.
- Imagens verificadas em images e Android Platform Tools no PATH ou
  fastboot.exe em bin/tool/Win do Toolbox.
- Entre em Super Fastboot pelo menu de inicialização do aparelho, conforme
  a documentação do projeto. EDL 9008 não é Fastboot.

Se o Windows mostrar Android com código 28, o script opcional
install_nx809j_bootloader_driver.ps1 consulta o Windows Update por um driver
assinado que corresponda exatamente a USB\VID_18D1&PID_D00D. Execute-o em
PowerShell como administrador. Ele registra o resultado ao lado do script.

## Uso

1. Abra o Toolbox e selecione 22.
2. Use 1 para validar os hashes e 2 para consultar o dispositivo.
3. Use 3 se o boot Silicium correto já estiver instalado. O script não
   consegue confirmar o conteúdo do boot pelo Fastboot.
4. Use 4 para gravar o boot no slot ativo e userdata.
   A confirmação APAGAR autoriza a substituição dos dados internos.
   Não desconecte o cabo.

O pré-voo exige um único dispositivo Fastboot, produto canoe ou NX809J,
bootloader desbloqueado, slot conhecido e partições suficientemente grandes.
Confirme na tela que o modo é Super Fastboot. A interface USB não prova isso.
Se uma consulta não for suportada, a instalação é interrompida.
O firmware base precisa ser conferido previamente pelo usuário.

O UEFI e a imagem Fedora locais continuam experimentais, sem teste de boot
físico validado. O script não altera AVB, não desbloqueia o aparelho e não
reinicia automaticamente. Uma confirmação OKAY do Fastboot não comprova
que Linux inicializará. Se houver falha após iniciar a gravação, preserve os
logs e o backup antes de tentar recuperar o aparelho.

Logs locais ficam em Fedora-NX809J/logs/fastboot-*. Podem conter o serial
do dispositivo. Não os publique. Imagens e backups permanecem privados.

## Arquivos

Copie Menu.bat, nx809j_fastboot.py e nx809j_images.py para Fedora-NX809J
na raiz do Toolbox. As duas imagens devem estar em Fedora-NX809J/images
com os nomes e hashes definidos em nx809j_images.py. Elas não acompanham
o código publicado.
