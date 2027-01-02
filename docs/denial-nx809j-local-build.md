# Compilação local do Denial para NX809J

## Estado em 24 de dezembro de 2026

O Linux Perpetua 7.4.0+ foi compilado localmente em Docker para ARM64. Foram gerados 996 módulos, com versão de kernel conferida. O teste básico `devices/check` terminou com código 0. A verificação adicional de bindings com dtschema 2026.12 terminou com código 1 e 12 registros de divergência. A compilação não comprova funcionamento no aparelho.

## Fontes fixadas

| Projeto | Revisão |
| --- | --- |
| [Linux Perpetua](https://github.com/denialwm/linux-perpetua) | `75caa529bfc2369362f183344b711a365db77f79` |
| [PhoneWave](https://github.com/denialwm/phonewave) | `aeb9c81acb7d5fe6b50bfc3d891ed1e4b701aa92` |
| [Denial](https://github.com/denialwm/denial) | `10582c954f4025bbae164c732341d9b74b85cf9d` |

## Divergências de bindings

O DTB compilado apresenta dois valores Qualcomm não aceitos pelo schema de raiz (`qcom,msm-id` e `qcom,board-id`), a propriedade `chosen/fdt-handoff`, a propriedade `pwm-fan/disable-regulator-at-stop` e o nome do nó `sram@14680000/modem-tables@3000`.

Há quatro registros de `fan-backstop` nos mapas térmicos de CPU, um registro para o grupo `fan0` a `fan4` em `skin-msm-thermal` e dois registros da propriedade `panel` nos nós Awinic `trigger@12` e `trigger@13`. O relatório completo está em `tools/denial-local-build/results/kernel-v74/dt-schema-findings.txt`.

Esses resultados mostram diferenças entre o DTB e os bindings disponíveis. Ainda é necessário confrontar cada caso com os drivers e a árvore do fabricante. Não se deve remover propriedades apenas para fazer a validação passar.

Nos dois registros Qualcomm, a mensagem é `False schema does not allow`. Ela não estabelece que os números de identificação estejam errados. O código local do driver `pwm-fan.c` lê explicitamente `disable-regulator-at-stop`, apesar da rejeição pelo binding. Há também um binding `arm/fdt-handoff.yaml` na árvore, e a validação do nó sob `chosen` ainda falha. Os mapas térmicos foram definidos no DTS e merecem verificação dos nomes e referências antes de qualquer alteração.

## Artefatos e limites

O arquivo local `nx809j-kernel-7.4.0-local.tar.gz` tem SHA256 `bfdcb53e004338ca826a2eec15aed437ec3ef082d465d2ec613ec0bc17bdabfb`. O manifesto em `tools/denial-local-build/results/kernel-v74/manifest.json` identifica os artefatos internos.

A montagem experimental de boot usa firmware e cabeçalho de uma referência publicada. O `init_boot` experimental também foi montado com BusyBox 1.37.0 e Dropbear compilados localmente para ARM64. A verificação estrutural AVB passou. As imagens permanecem marcadas como não instaláveis e não foram testadas no telefone. A montagem oficial exige um template de vault não disponível nesta execução.

O build completo do espaço de usuário ainda está em andamento. O comando de release do Flutter rejeitou um hash diferente do registrado no projeto. O caminho de desenvolvimento local do próprio projeto está sendo usado para avaliar a compilação sem alterar o hash oficial.

## Reproduzir

Os scripts estão em [tools/denial-local-build](../tools/denial-local-build/README.md). Os volumes Docker contêm os arquivos grandes e as fontes. Nenhum firmware, chave privada ou imagem de partição é publicado neste repositório. Os scripts não acessam o smartphone.
