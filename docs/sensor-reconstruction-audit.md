# Auditoria da reconstrução do sensor

> **Atualização** · A substituição completa foi testada após esta auditoria.
> Veja o [resultado no aparelho](sensor-full-replacement-result.md).

## Português

### Resultado

A variante isolada `nx809j_sensor_probe` carregou no NX809J e passou nos
ensaios de sysfs. O candidato `zte_sensor_sensitivity` tem código reconstruído
e testes locais aprovados. A substituição do módulo original pelo candidato
completo continua sem validação no aparelho. Não há comprovação de
equivalência funcional de 100%.

A comparação do fonte atual com a análise do módulo original confirmou os
valores iniciais, os oito atributos, a leitura e escrita, os limites de
habilitação 0/1 e de eixo 0–200, e o bloqueio por mutex das escritas de
habilitação. As duas suítes locais passaram. A variante altera os nomes da
classe e dos dispositivos para coexistir com o original.

### Atrasos

Não foram encontrados atrasos deliberados, temporizadores ou filas de trabalho
no código reconstruído. O módulo original analisado não importa funções de
espera ou temporização. As operações de sysfs, os bloqueios, os registros
do kernel e o escalonamento ainda podem acrescentar tempo.

A medição no aparelho executou 60 ciclos alternados de abrir, ler e fechar
`gyro_x` em cada interface. A mediana foi 6,719 µs no original e 5,104 µs
na variante. Os percentis 95 foram 9,271 µs e 5,417 µs. Não houve erros.
São tempos de chamada completa em uma única coleta, sujeitos a carga e logs.
Eles não medem latência de eventos do sensor nem demonstram vantagem estável.
[Dados](../validation/sensor-sysfs-latency.json) · [Medidor](../tools/sensor_sysfs_latency.c)

O jogo consulta o Lab a cada 2 segundos após concluir a consulta anterior.
O Lab mantém o resultado em cache por 1,5 segundo. Isso pode atrasar a
visualização e aplicação no jogo. O processo auxiliar root tem limite de
espera de 6 segundos e é encerrado após 10 segundos sem consultas.
Esses tempos pertencem aos aplicativos. A latência da HAL e do consumidor
original não foi medida neste ensaio.

### Diferenças e limites

- A inicialização reconstruída verifica erros e devolve a falha. O
  `init_module` original observado chama o registro e retorna zero mesmo
  quando o registro falha.
- A limpeza reconstruída remove atributos, dispositivos, regiões de números
  de dispositivo e classe. A função original de remoção observada remove
  atributos e libera a memória. Os caminhos de erro também diferem.
- As mensagens de log e seus valores não são idênticos aos originais.
  A implementação não promete identidade binária.
- Os eixos são valores independentes. Não foi demonstrada leitura atômica
  conjunta dos três eixos. O consumidor original aplica a escala X/Y do
  giroscópio no framework. O comportamento de aceleração no consumidor
  permanece sem identificação.
- A auditoria histórica de paridade 21/21 se refere a outro candidato e
  outro hash. Ela não certifica o binário correspondente ao fonte atual.
  Os testes do jogo validam a escala local e não a substituição da HAL.

Para repetir a medição, compile o medidor com o NDK para AArch64 e execute-o
com acesso de leitura root, com as duas interfaces presentes. O medidor só lê
sysfs. Remova o executável temporário após o teste. Uma validação de substituição
exige um plano separado de recuperação e autorização específica para carregar
o candidato completo.

## English

The isolated probe loaded and passed sysfs checks on the NX809J. The full
reconstructed candidate passed host tests. Full replacement and absolute
functional equivalence remain unverified.

The current source preserves defaults, eight attributes, input bounds and
enable locking. Initialization, error handling, teardown and log messages
differ from the stock module. The historical 21/21 parity report covers a
different candidate hash and does not certify this source.

No explicit delay was found in the reconstructed driver. The stock module
has no imported sleep or timing functions. A single 60-sample-per-path
open/read/close run measured median 6.719 µs for stock and 5.104 µs for the
probe. Scheduling and logging affect these numbers. Sensor event latency
was not measured.

The game polls every 2 seconds after each completed query and the Lab caches
for 1.5 seconds. Root reader timeout is 6 seconds and idle cleanup is
10 seconds. These are application timings. Controlled physical rotation,
full replacement and system-wide integration remain pending.

The linked sampler reads sysfs only. Build it for AArch64 with the Android
NDK, run with root read access while both interfaces exist, and remove the
temporary executable afterward. Loading a replacement requires a separate
recovery plan and specific authorization.
