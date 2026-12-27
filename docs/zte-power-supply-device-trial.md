# Ensaio físico de zte_power_supply / Physical trial

[Português](#português) · [English](#english)

## Português

**Ensaio físico concluído com boot e identidade do candidato validados.** O Coding-BR está ativo no slot A. O [resultado pós-boot](../validation/zte-power-supply-device-result.json) registra os identificadores, as três leituras e os limites. Antes da gravação, o original estava ativo com dois dependentes. O [registro prévio](../validation/zte-power-supply-trial-preflight.json) contém os dados observados.

### Resultado no aparelho

Com autorização, reiniciamos no TWRP, verificamos os hashes e a ausência de montagens dos alvos, gravamos `vendor_dlkm_a` e `vbmeta_a` e conferimos os dois hashes. O Android iniciou com SELinux enforcing. Não foi necessária restauração.

O Build ID carregado `8b9ad415024d779db8bcd9468b3abc722daa34fb` coincide com o candidato. O módulo expôs `coding-br-power-supply-1` e srcversion `86E115CBCA65EC9F738A80D`. Os dependentes `qti_battery_charger` e `zte_charger_policy` estavam presentes, assim como `zte_battery` e `zte_usb`. O verificador de leitura passou e não encontrou marcadores de erro relacionados nos logs consultados.

Nas três leituras, a bateria estava em 100%, saúde Good, temperatura de 35 °C, estado Charging e corrente informada de 0. A carga efetiva, as transições de carga, suspensão, retomada e estabilidade prolongada continuam sem comprovação.

### Correções e verificações

- A busca por lista agora mantém uma referência de dispositivo para cada resultado. Em caso de lista insuficiente, libera as referências adquiridas e retorna o erro. A leitura de phandles também libera as referências dos nós.
- Os testes de host cobrem sucesso, tamanho negativo e falta de espaço. Os dois convidados ARM64 passaram 10 ciclos cada. Os testes virtuais usam fontes de energia simuladas.
- Os 28 CRCs exportados coincidem. Os seis símbolos usados pelos dois dependentes coincidem. O novo import `get_device` tem CRC `0x2d56d2a6`, observado em [oito módulos da imagem ativa](../validation/zte-power-supply-trial-get-device.json).
- A [assinatura CMS](../validation/zte-power-supply-trial-signature.json) foi verificada com o certificado público [Coding-BR](../certificates/coding-br-zte-misc-protected.pem). A confiança do kernel nessa chave permanece desconhecida. A configuração observada tem proteção de assinatura de módulos habilitada e imposição geral desabilitada (`sig_enforce=N` em execução). RSA e SHA-256 estão disponíveis no kernel. A aceitação deste módulo continua sem teste.
- A [comparação de funções](../validation/zte-power-supply-nx769j.json) encontrou 25 de 47 corpos com bytes iguais antes das relocações. A equivalência funcional completa permanece sem comprovação.

### Imagens e recuperação

O par de teste está em `.build/zte-power-supply-trial-images/test/`. O par anterior está em `.build/zte-power-supply-trial-images/recovery/`. Os arquivos ficam no computador. O [relatório das imagens](../validation/zte-power-supply-trial-images.json) contém os hashes completos.

| Arquivo | SHA-256 |
|---|---|
| Teste vendor_dlkm | `c7bc6b853725231bdf4b91b1fc1a5b4f7a0a779600bf16b125230d313ad625b8` |
| Teste vbmeta | `8780c763f9b81ecf44f1ffee0d24e7a851d7f92cb15fd40492d7c7df65e07103` |
| Recuperação vendor_dlkm | `c83d6132e7c298fd820785393b85eca510ffaf39819bee6d43472ed9b7b676c5` |
| Recuperação vbmeta | `d57528d121da3ae805ab18a9b865a49b7d824bc96b55968b28060407cc305434` |

Duas gerações independentes produziram arquivos idênticos. A comparação confirmou alteração somente no módulo alvo entre os arquivos extraídos, metadados iguais em 319 caminhos, árvore de integridade e assinatura de vbmeta válidas. A chave AVB, o rollback e os outros 23 descritores foram preservados. O par de recuperação coincide com as partições ativas lidas por USB.

### Ordem do ensaio

1. Obter autorização específica para gravar `vendor_dlkm_a` e `vbmeta_a`, reiniciar e restaurar o par anterior se necessário. Uma falha pode impedir a inicialização.
2. Revalidar acesso ao TWRP, slot, mapeamentos, tamanhos, partições desmontadas e hashes atuais. O TWRP não foi revalidado nesta etapa. Interromper se qualquer verificação divergir.
3. Com autorização e recuperação disponível, gravar o par de teste no ambiente de recuperação e conferir ambos os hashes antes do boot. Se houver erro, restaurar e conferir o par anterior antes de sair da recuperação.
4. Após o boot, executar o verificador de leitura abaixo. Conferir identidade do módulo, dependentes, logs e estado da bateria.
5. Observar a carga em condições normais, sem alterar limites, corrente ou temperatura por software. Suspensão, retomada e carga prolongada exigem observação adicional. Restaurar o par anterior se houver regressão.

~~~sh
python3 tools/probe_zte_power_supply_trial.py --adb /caminho/para/adb
~~~

O verificador foi executado no aparelho antes da instalação e identificou corretamente o original. Um resultado PASS após o boot comprova a identidade e os controles de leitura, com funcionamento físico ainda sujeito a observação.

## English

**The physical boot and module identity checks passed. The Coding-BR candidate is active on slot A.** The [post-boot report](../validation/zte-power-supply-device-result.json) records the matching build ID, two live consumers, and three battery readings. The test and recovery image pairs are under `.build/zte-power-supply-trial-images/`. Both builds were byte-identical, and the recovery pair matches the active partitions read over USB. The [image report](../validation/zte-power-supply-trial-images.json) records the hashes.

The candidate passed 28 export CRC checks and 20 simulated ARM64 cycles. The CMS signature was verified locally. Kernel trust and physical charging behavior remain unverified. The device has two live consumers of the original provider.

The authorized trial wrote `vendor_dlkm_a` and `vbmeta_a`, reboot after revalidating TWRP access, slot, mappings, sizes, unmounted partitions and hashes. Both hashes were verified before boot. No rollback was needed. Battery was already full and current_now read zero. Charging transitions, suspend/resume, thermal behavior and long-term operation remain unverified.
