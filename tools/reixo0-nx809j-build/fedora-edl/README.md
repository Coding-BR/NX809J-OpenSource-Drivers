# Fedora / Project Silicium no NX809J

Integração experimental ao ZTE Toolbox. As imagens foram verificadas offline.
O boot físico e o fluxo EDL deste menu ainda não foram testados no aparelho.
O UEFI não tem autenticação de fabricante e a compatibilidade com o firmware
instalado não foi confirmada. Consulte o relatório de montagem na pasta
NX809J-Reixo0-Mainline antes de usar.

## Requisitos

- Windows, Python 3 e ferramentas Qualcomm já presentes no Toolbox.
- REDMAGIC 11 Pro NX809J, firmware REDMAGICOS 11.0.18 UN/GB conforme o projeto.
- Bootloader realmente desbloqueado e possibilidade de restauração EDL.
- Espaço para as imagens e pelo menos 13 GiB livres para a leitura de verificação.
  Backup completo de userdata exige espaço adicional igual ao tamanho da partição.

## Uso

Abra o Toolbox e selecione 22. Primeiro use 1 para verificar as imagens.
Confirme o slot ativo no bootloader antes de entrar em EDL. A detecção de
COM 9008 não prova o modelo nem o slot ativo. Confira o modelo antes de usar.
Use 2 para ler a GPT e conferir a geometria. O acesso EDL carrega o programador
NX809J em RAM e configura UFS. Nenhuma partição é gravada nessa opção.
Se o alvo recusar a ferramenta ou a configuração, a operação para antes de gravar.

Use 3 somente se precisar substituir o boot pelo candidato local. A opção
salva o boot selecionado, grava somente esse boot e compara a leitura posterior.
Se Silicium já estiver instalado com o mesmo hash, pule essa opção.

Use 4 para instalar Fedora em userdata. A opção exige que o boot do slot
informado corresponda ao candidato local. Ela oferece backup integral ou
continuação sem backup. **A gravação apaga os dados Android e arquivos internos.**
O backup pode ter centenas de GB. A confirmação final exige APAGAR.
Depois da gravação, a leitura dos 12 GiB iniciais é comparada ao conteúdo sparse.
Não desconecte o cabo durante leitura ou gravação.

A opção 5 restaura somente backups de boot criados pelo menu, com hash e
geometria conferidos. Backup de userdata exige restauração EDL específica;
guarde-o em local privado. Não há reinicialização automática. Se ocorrer
falha após iniciar uma gravação, preserve os logs e o backup e não reinicie
até conferir a leitura e a recuperação.

Os logs de cada sessão ficam em Fedora-NX809J/logs/nx809j-edl-*.
Após uma falha, a pasta pode conter arquivos grandes de leitura.
Backups persistentes ficam em backups. Imagens, backups e credenciais são
privados e não devem ser publicados.

## Instalação dos scripts

Copie Menu.bat, nx809j_edl.py e este README para uma pasta Fedora-NX809J
na raiz do Toolbox, ao lado de bin. Coloque as duas imagens verificadas em
Fedora-NX809J/images com os nomes definidos no script. Os arquivos de imagem
não fazem parte do código publicado.

No menu principal do Toolbox, associe uma opção a uma chamada de Menu.bat e
retorne ao menu principal. O script usa os executáveis existentes em
bin/tool/Win e o programador existente em bin/res/NX809J/devprg.

Para executar os testes sem telefone, rode
python -m unittest discover -s fedora-edl -v
na pasta que contém o diretório fedora-edl do código-fonte.
