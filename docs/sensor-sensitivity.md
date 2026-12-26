# zte_sensor_sensitivity

**Atualização** · O [consumidor original foi identificado](consumer-investigation.md). O serviço Android lê os atributos de giroscópio e aplica ganhos na conversão de eventos. A variante isolada continua sem integração comprovada. As notas abaixo registram etapas históricas.

**Update** · The [original consumer is identified](consumer-investigation.md). Android reads the gyro attributes and applies gains during event conversion. Integration of the isolated probe remains unverified. The notes below are historical.

## English

The first review corrected sysfs names to match the NX809J interfaces observed over ADB. The original exposes accel_enable, accel_x, accel_y, accel_z and corresponding gyro names under /sys/class/sensors_sensitivity/. The observed initial values were 0 for enable and 100 for each axis.

The reconstructed driver now handles class, character device region, device and sysfs creation failures, unwinds acquired resources in reverse order and returns initialization errors. Host tests cover allocation failures, each sysfs creation failure, cleanup and attribute names.

An ARM64 diagnostic build succeeded with the recorded device configuration and diagnostic symbol versions. Its imports match the original CRCs for shared symbols and add unregister_chrdev_region. The vermagic matches the observed release. This does not establish complete ABI or behavioral equivalence. No sensor module was loaded or installed. A future isolated test needs distinct sysfs names and careful review of sensor behavior.

## Português

A revisão corrigiu os nomes sysfs conforme as interfaces observadas no NX809J por ADB. O original expõe accel_enable, accel_x, accel_y, accel_z e os nomes correspondentes de gyro em /sys/class/sensors_sensitivity/. Os valores observados foram 0 para enable e 100 para cada eixo.

O código reconstruído agora trata falhas de criação da classe, dos números de dispositivo, dos dispositivos e dos arquivos sysfs. A limpeza libera os recursos na ordem inversa e a inicialização retorna erros. Os testes locais cobrem falhas de alocação, cada falha de criação sysfs, limpeza e nomes dos atributos.

A compilação diagnóstica ARM64 passou com a configuração registrada e versões diagnósticas de símbolos. Os CRCs dos imports comuns coincidem com os originais e há um novo import unregister_chrdev_region. O vermagic coincide com a versão observada. A equivalência completa de ABI e comportamento continua pendente. Nenhum módulo de sensores foi carregado ou instalado. Um futuro teste isolado exige nomes sysfs distintos e revisão do comportamento dos sensores.

## Host test

```sh
clang -std=gnu11 -O2 -Wall -Wextra -Werror -Wno-unused-parameter -Wno-missing-field-initializers -Wno-sign-compare drivers/zte_sensor_sensitivity/tests/host_test.c -o host-test
./host-test
```

## Isolated probe / Variante isolada

The [nx809j_sensor_probe](../drivers/nx809j_sensor_probe/) variant uses the class and device names nx809j_sensor_probe, nx809j_probe_accel and nx809j_probe_gyro. It preserves the original attribute names within the new devices. Values are independent of the original driver. No hardware calibration or sensor HAL integration has been validated.

A variante usa classe e dispositivos próprios para evitar colisões com o original. Os valores são independentes. A calibração física e a integração com a HAL de sensores continuam sem validação.

The diagnostic ARM64 build and host tests passed. See [build summary](../validation/sensor-probe.json). Loading in the kernel and Magisk packaging remain pending. A future test must confirm the active Build ID, compare initial values and exercise writes only in the isolated namespace.

A compilação diagnóstica ARM64 e os testes locais passaram. A carga no kernel e o pacote Magisk permanecem pendentes. O ensaio futuro deve confirmar o Build ID ativo, comparar valores iniciais e testar escritas somente nos dispositivos isolados.

## Magisk · first device test / primeiro teste no aparelho

The signed nx809j_sensor_probe loaded on the NX809J with the original active. Eight isolated attributes passed read, write, invalid-value and restore checks. The temporary module was unloaded successfully. The Magisk service was subsequently installed and run manually with status OK. Build ID and signed file hash were checked. Automatic loading passed after one reboot.

A variante assinada carregou com o original ativo. Os oito atributos isolados passaram em leitura, escrita, rejeição de valor inválido e restauração. O módulo temporário foi removido. O serviço Magisk foi instalado e executado manualmente com status OK. Build ID e hash do arquivo assinado foram conferidos. A carga automática passou após uma reinicialização.

[Service](../magisk/nx809j_sensor_probe/service.sh) · [Test results](../validation/sensor-kernel.txt)

The certificate belongs to the existing project key. The kernel does not require trust in this certificate on the tested device. The service expects the exact signed binary hash. This repository omits the binary and private key. Disable the module in Magisk and reboot to stop its automatic load.

O certificado usa a chave existente do projeto. O kernel do aparelho testado não exige confiança nesse certificado. O serviço exige o hash exato do binário assinado. O repositório omite o binário e a chave privada. Para interromper a carga automática, desative o módulo no Magisk e reinicie.

## Reboot verified / Reinicialização verificada

A subsequent Android reboot changed the boot ID. Both drivers were live, the Magisk service reported OK, the active Build ID matched the signed probe and all eight isolated attributes had their expected defaults.

Uma reinicialização posterior mudou o identificador de boot. Ambos os drivers estavam ativos, o serviço Magisk registrou OK, o Build ID ativo conferiu com a variante assinada e os oito atributos isolados apresentaram os valores iniciais esperados.

## Physical sensor observations / Observações físicas

An Android NDK sensor client collected 478 accelerometer and 476 gyroscope events over approximately eight seconds. The mean acceleration magnitude was 9.8148 m/s² and the mean angular rate magnitude was 0.0011 rad/s. [Summary](../validation/sensor-samples.json) · [Sampler](../tools/sensor_sample.c)

The sample confirms that Android delivered physical sensor events during the observation. The isolated probe stores its own sysfs values. No connection between those values and the sensor HAL has been established. Physical calibration response remains unverified. No original sysfs settings were changed.

Um cliente NDK coletou 478 eventos do acelerômetro e 476 do giroscópio em cerca de oito segundos. A magnitude média da aceleração foi 9,8148 m/s² e a da velocidade angular foi 0,0011 rad/s. A coleta confirma a entrega de eventos físicos pelo Android durante a observação. A variante guarda valores sysfs próprios. Ainda não foi demonstrada uma ligação desses valores com a HAL. A resposta da calibração física continua sem validação. Nenhuma configuração sysfs original foi alterada.

## HAL and sysfs investigation / Investigação da HAL e sysfs

The vendor init script grants system ownership and mode 0664 to the eight original attributes at post-fs-data. This establishes access permissions. The sensor HAL uses sensors.qsh.so. A 12-second openat trace of the running multihal process, including a sensor sampling session, showed no opens of these attributes. A static search of selected vendor sensor libraries and factory tools found no literal references to the class or enable attributes. The search does not cover every application or boot-time access. No consumer or calibration effect has been established.

O script init do fornecedor atribui os oito atributos originais ao usuário e grupo system com modo 0664 em post-fs-data. Isso estabelece as permissões de acesso. A HAL utiliza sensors.qsh.so. Um rastreamento openat de 12 segundos do processo multihal durante a coleta não mostrou abertura desses atributos. A busca estática em bibliotecas e ferramentas selecionadas não encontrou referências literais à classe ou aos atributos enable. A busca não cobre todos os aplicativos ou acessos durante o boot. Nenhum consumidor ou efeito de calibração foi confirmado.

The original module's imported functions include sysfs creation, allocation, parsing and locking. The reconstructed probe holds independent values. The next investigation is to locate a system process that reads or writes the original attributes and establish how it passes settings to the sensor stack. Avoid assuming that changing the probe affects physical sensors.

Os imports do módulo original incluem criação de sysfs, alocação, conversão de valores e bloqueios. A variante guarda valores independentes. A próxima investigação é localizar o processo que lê ou escreve os atributos originais e verificar como transmite as configurações à pilha de sensores.

## Callback tracing / Rastreamento dos callbacks

Temporary kprobes monitored all 16 original sysfs show/store callbacks in an isolated tracing instance. Two 10-second runs captured the deliberate test read of accel_x only. The second run included Android accelerometer and gyroscope sampling. No other callback invocation was observed. All temporary probes and the tracing instance were removed. Original settings remained 0 for enable and 100 for axes.

This confirms the tracing worked for the deliberate read. It leaves the consumer unidentified during the observation window. A boot-time or user-interface consumer remains possible. The controlled physical A/B test was deferred because the consumer and expected effect are unknown.

Kprobes temporários monitoraram os 16 callbacks show/store do sysfs original em uma instância isolada. Duas execuções de 10 segundos registraram apenas a leitura de teste de accel_x. A segunda incluiu coleta de acelerômetro e giroscópio pelo Android. As sondas e a instância foram removidas. Os valores originais permaneceram 0 para enable e 100 para os eixos.

O rastreamento funcionou para a leitura de controle. O consumidor continua desconhecido durante a janela observada. Pode haver acesso no boot ou pela interface do usuário. O ensaio físico A/B ficou pendente enquanto o consumidor e o efeito esperado permanecem desconhecidos.

## Boot observation / Observação no boot

A temporary Magisk post-fs-data script registered the 16 callbacks and enabled a separate tracing instance. The service stopped tracing 15 seconds after boot completion and removed the probes. The captured trace contained no callback events. Android boot completed and both sensor modules remained live. The temporary Magisk module was removed.

This covers the interval after Magisk post-fs-data setup. Earlier vendor init and kernel initialization are outside the capture. No consumer was identified. The capture has no independent positive control during boot.

Um script temporário do Magisk registrou os 16 callbacks e habilitou uma instância separada de rastreamento. O serviço encerrou a captura 15 segundos após a conclusão do boot e removeu as sondas. A captura não registrou eventos dos callbacks. O Android iniciou e os dois módulos continuaram ativos. O módulo temporário foi removido.

A janela começa após a preparação post-fs-data do Magisk. O init anterior do fornecedor e a inicialização do kernel ficam fora da captura. Nenhum consumidor foi identificado. Não houve controle positivo independente durante o boot.

## GameSpace static analysis / Análise estática do GameSpace

A scan of installed system APK dex files found direct references in GameSpace before the scan was stopped. The APK package is cn.nubia.gamelauncher. Android SDK dexdump showed PerformanceUtils.writeGyroSenNode writing gyro_x and gyro_y through writeNodeValue. That method uses FileWriter and BufferedWriter. PerformanceUtils$1.run writes gyro_enable and conditionally calls writeGyroSenNode when a two-element array is present. enableGyroSenFun posts the runnable to a Handler when available.

This identifies a concrete potential writer of the original sysfs nodes. Runtime execution and physical effects remain unverified. No direct references to accel nodes were found in the inspected GameSpace dex files. The broader APK scan was stopped after finding this candidate.

Uma busca nos dex dos APKs de sistema encontrou referências diretas no GameSpace antes de ser interrompida. O pacote é cn.nubia.gamelauncher. O dexdump do Android SDK mostrou PerformanceUtils.writeGyroSenNode escrevendo gyro_x e gyro_y por writeNodeValue. Esse método usa FileWriter e BufferedWriter. PerformanceUtils$1.run escreve gyro_enable e chama writeGyroSenNode quando há um array de dois elementos. enableGyroSenFun publica o runnable em um Handler quando disponível.

O código identifica um possível escritor dos atributos originais. A execução em tempo real e os efeitos físicos continuam sem confirmação. Não foram encontradas referências diretas aos atributos de aceleração nos dex examinados do GameSpace. A busca mais ampla foi interrompida após localizar esse candidato.
