# Assinatura Coding-BR e gravação do driver de sensores

## Português

### Estado da assinatura

O candidato `zte_sensor_sensitivity` foi assinado localmente com o certificado
`CN=Coding-BR, O=Coding-BR` e SHA-256. A assinatura foi verificada com
o [certificado público](../validation/certificates/coding-br-sensor.pem).
A impressão SHA-256 do certificado é
`A0:F7:68:E0:10:9E:51:1C:95:95:C6:C6:70:13:21:61:15:6A:62:63:11:E0:C4:DA:DF:7F:39:4A:36:36:DD:2B`.

O certificado novo usa a mesma chave de projeto da assinatura de teste anterior.
O código do módulo permaneceu idêntico. O certificado é autoassinado e não
estabelece confiança oficial da Nubia ou do Android. A chave privada fica
somente no computador e não deve ser publicada.

**A versão Coding-BR ainda não foi gravada no smartphone.** O driver ativo
continua sendo a versão testada com o assinante anterior
`NX809J Sensor Candidate Validation`. O hash do arquivo ativo é
`d97276755bd5d68e4481d022b1fe302e49f50e1b4604f67f6ae58da0193f47f4`.

A nova imagem foi preparada e verificada offline. O [resumo](../validation/coding-br-sensor-signature.json)
contém os hashes. A instalação da nova assinatura exige outra gravação das
partições de teste e reinicialização.

### Como assinar uma cópia local

O utilitário remove a assinatura anterior de uma cópia, preserva o conteúdo
ELF, assina com o certificado fornecido e verifica a assinatura CMS. Ele não
acessa o aparelho e não sobrescreve arquivos existentes.

~~~bash
python3 tools/sign_sensor_candidate.py \
  --input /caminho/modulo.ko \
  --output /caminho/novo-modulo.ko \
  --key /caminho/privado/chave.pem \
  --cert validation/certificates/coding-br-sensor.pem \
  --sign-file /caminho/kernel/scripts/sign-file
modinfo -F signer /caminho/novo-modulo.ko
sha256sum /caminho/novo-modulo.ko
~~~

A chave precisa corresponder ao certificado. A verificação local confirma a
assinatura, enquanto a aceitação pelo kernel depende da política do aparelho.

### Método usado no teste anterior

1. **Preparação** · Compilamos o candidato ARM64 para o kernel em uso e
   comparamos os CRCs de importação com um módulo já carregado. Uma cópia com
   nomes isolados passou nos oito atributos sysfs e foi descarregada.
2. **Imagem** · Substituímos apenas `lib/modules/zte_sensor_sensitivity.ko`
   na árvore de `vendor_dlkm`. A extração de conferência confirmou os demais
   arquivos. Recriamos a árvore de integridade e o `vbmeta` de teste com uma
   chave local. A assinatura do módulo e a chave AVB são independentes.
3. **Recuperação** · Guardamos os backups originais de `vendor_dlkm_a` e
   `vbmeta_a` no computador. Entramos no TWRP por USB, confirmamos o slot A,
   os tamanhos, o acesso de escrita e os hashes dos backups.
4. **Gravação** · Com as imagens e os backups conferidos no TWRP, gravamos
   somente essas duas partições. Conferimos os hashes gravados antes de
   reiniciar. O procedimento tinha restauração das duas imagens em caso de
   erro durante a gravação.
5. **Validação** · Após o boot, conferimos a versão do módulo carregado, o
   hash do arquivo, os oito atributos, os eventos dos sensores e a leitura
   dos ganhos pelo Android. Restauramos os valores sysfs e removemos o
   rastreamento. Depois removemos a variante isolada do Magisk e confirmamos
   outra inicialização com o driver completo ativo.

O [resultado no aparelho](sensor-full-replacement-result.md) se refere à
assinatura anterior. A imagem Coding-BR foi montada com o mesmo método e
verificada offline. Ela altera o arquivo do módulo e o descritor AVB de
`vendor_dlkm`. A árvore de teste não contém FEC. O `vbmeta` usa a chave local
de teste com flags zero. A aceitação pelo bootloader pode variar.

### Antes de qualquer nova gravação

- Obtenha autorização específica para a nova imagem e reinicialização.
- Confirme acesso ao TWRP, slot ativo, tamanhos e partições graváveis.
- Verifique os hashes dos backups originais e das imagens novas. Preserve
  também as imagens atualmente instaladas se quiser retornar ao estado de
  teste anterior.
- Verifique que não há atualização ou snapshot de partição pendente.
- Mantenha o computador e os backups disponíveis. Se o boot falhar, entre
  no TWRP e restaure o par de imagens correspondente ao estado desejado,
  conferindo os hashes antes de reiniciar.
- A troca pode impedir o boot. A aceitação de uma chave AVB local e a
  recuperação por escrita não são garantidas.

## English

The local candidate is signed with a self-signed `Coding-BR` certificate.
Its module payload is unchanged. The certificate uses the previous project
signing key. The [public certificate](../validation/certificates/coding-br-sensor.pem)
and [hashes](../validation/coding-br-sensor-signature.json) are available.
The private key remains local.

**The Coding-BR build is not installed.** The active driver still has the
previous signer, as recorded in the Portuguese section. New offline
`vendor_dlkm` and `vbmeta` test images have been verified. Installing them
requires separate authorization and a reboot.

The previous test used TWRP, verified backups and partition sizes, replaced
only the sensor module in the filesystem, rebuilt the AVB hashtree and test
vbmeta, and verified written hashes before rebooting. It then checked the
loaded module, sysfs and Android sensor events. AVB uses a local test key and
the test hashtree has no FEC. Recovery requires the matching original
partition pair and verified hashes. Boot and recovery are not guaranteed.
