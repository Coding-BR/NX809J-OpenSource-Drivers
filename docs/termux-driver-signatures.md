# Assinaturas no Termux / Driver signatures in Termux

[Português](#português) · [English](#english)

## Português

No NX809J, o Termux exibe o relatório dos quatro drivers Coding-BR. Abra o Termux e execute

```bash
cat ~/nx809j-drivers.txt
```

Para limpar a tela antes

```bash
clear && cat ~/nx809j-drivers.txt
```

O relatório mostra o nome do módulo, o estado observado, o assinante, o resultado da verificação e a impressão SHA-256 do certificado. O arquivo foi criado na pasta pessoal do Termux a partir da verificação via USB em 26 de dezembro de 2026. O comando lê essa coleta salva. Ele não refaz a verificação em tempo real.

| Módulo | Assinante | Evidência |
|---|---|---|
| `zte_sensor_sensitivity` | Coding-BR | [Sensor](../validation/coding-br-deployment.json) |
| `zte_imem_info` | Coding-BR | [IMEM](../validation/imem-deployment.json) |
| `zlog_exception` | Coding-BR | [zlog](../validation/zlog-exception-deployment.json) |
| `zte_stats_info` | Coding-BR | [Estatísticas](../validation/zte-stats-info-deployment.json) |

Os certificados dos quatro módulos têm impressões digitais diferentes. São certificados locais do projeto e não estabelecem confiança OEM.

Na coleta, conferimos via USB o estado `live` e a identidade em execução por srcversion ou Build ID. Copiamos os arquivos dos módulos do aparelho, comparamos os hashes e verificamos suas assinaturas PKCS#7 com OpenSSL e os [certificados públicos](../validation/certificates/). O relatório foi salvo no diretório pessoal do Termux. Para atualizar o relatório após uma mudança de driver, repita a verificação via USB antes de substituir o arquivo.

Para consultar o estado atual por USB, com ADB autorizado, execute no computador

```bash
adb shell cat /sys/module/zte_sensor_sensitivity/initstate
adb shell cat /sys/module/zte_imem_info/initstate
adb shell cat /sys/module/zlog_exception/initstate
adb shell cat /sys/module/zte_stats_info/initstate
adb shell sha256sum /vendor_dlkm/lib/modules/zte_sensor_sensitivity.ko /vendor_dlkm/lib/modules/zte_imem_info.ko /vendor_dlkm/lib/modules/zlog_exception.ko /vendor_dlkm/lib/modules/zte_stats_info.ko
```

Esses comandos consultam o estado e os hashes dos arquivos. A validação criptográfica da assinatura exige verificar o PKCS#7 com o certificado correspondente.

## English

Open Termux on the NX809J and run

```bash
cat ~/nx809j-drivers.txt
```

To clear the screen first

```bash
clear && cat ~/nx809j-drivers.txt
```

The report displays all four module names, observed state, signer, signature verification result and certificate SHA-256 fingerprints. It is a saved USB verification snapshot from December 26, 2026. Reading the file does not repeat verification.

All four modules are signed as Coding-BR using distinct local certificates. The certificates do not establish OEM trust. The USB check compared live module identity, device file hashes and PKCS#7 signatures verified with OpenSSL and the public project certificates. Repeat verification and update the report after a driver change.

The ADB commands above read current module states and file hashes. Cryptographic verification also requires checking the PKCS#7 signature with the matching certificate.

[Device dashboard](../inventory/device-status.md) · [Sensor signing and installation](coding-br-signature-and-safe-install.md) · [IMEM deployment](imem-deployment-result.md) · [zlog deployment](zlog-exception-deployment.md) · [Stats deployment](zte-stats-info-deployment.md)
