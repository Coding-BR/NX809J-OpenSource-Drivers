# qcom-pmic-ecid · Variante corrigida / Corrected variant

> **Atualização / Update** A variante está ativa e passou no ensaio de atributos. / The variant is live and passed attribute checks. [Ensaio / Trial](qcom-pmic-ecid-managed-device-trial.md). As notas abaixo descrevem a preparação.

[Português](#português) · [English](#english)

## Português

**Preparação local aprovada. O original continua ativo no NX809J.** A variante corrigida foi compilada, assinada como Coding-BR e incluída em imagens de teste e recuperação verificadas localmente. Nenhuma partição foi gravada nesta etapa.

O driver lê o ECID do PMIC e publica atributos no sysfs. A leitura somente consulta o formato dos atributos atuais, sem registrar identificadores. Foram observados 10 atributos com formato válido.

### Correções

A fonte de referência verificava o ponteiro do dispositivo pai após `device_create`. A variante verifica o resultado da criação e libera o identificador em caso de falha. A leitura do regmap termina antes da publicação do atributo. A remoção usa `device_unregister` e libera o identificador. A falha de registro do driver desfaz o registro da classe. A cópia para variáveis alinhadas evita acessos desalinhados na formatação.

Os testes usam as funções da variante com uma simulação da API do kernel. Passaram a formatação, sete falhas de probe, o ciclo de criação e remoção e três caminhos de inicialização. A comparação encontrou 19 CRCs comuns iguais. Os 20 imports da variante coincidem com a tabela de símbolos usada. A lista de imports mudou com a correção. A variante difere do original e a equivalência integral permanece sem comprovação.

### Origem e reprodução

A [fonte pública](../references/nx809j-qcom-pmic-ecid/SOURCE.md) vem de Crisp-los, revisão `e3790eee85fb8ebee9df53b6fe198980b5a76467`, sob GPL-2.0-only. O registro contém o hash da fonte publicada. A cópia local de referência está em [drivers](../drivers/qcom-pmic-ecid/). A [variante](../variants/managed/qcom-pmic-ecid/) preserva o aviso de licença. O [registro de auditoria](../validation/qcom-pmic-ecid-managed-candidate.json) contém os hashes da variante e do módulo.

O [script de compilação](../tools/build_qcom_pmic_ecid_managed.sh) exige os caminhos do kernel preparado, tabela de símbolos, módulo original, certificado, chave privada e uma pasta de saída nova. A chave privada permanece local. Os [testes](../variants/managed/qcom-pmic-ecid/tests/run.py) podem ser repetidos com `python3 variants/managed/qcom-pmic-ecid/tests/run.py`.

### Imagens e limites

[Pré-verificação e hashes](../validation/qcom-pmic-ecid-managed-image-preflight.json) registram a correspondência do backup com as partições ativas. A imagem de teste altera somente `qcom-pmic-ecid.ko`. Os 319 caminhos mantêm seus metadados e os outros 23 descritores AVB foram preservados.

As imagens estão em `.build/qcom-pmic-ecid-managed-prepared/test/` e `.build/qcom-pmic-ecid-managed-prepared/recovery/`. O [preparador](../tools/prepare_qcom_pmic_ecid_managed_image.py) não acessa o aparelho.

A aceitação pelo kernel, a leitura real do PMIC pela variante e a confiança do kernel no certificado permanecem sem teste. Gravar `vendor_dlkm_a` e `vbmeta_a` pelo TWRP e reiniciar exige autorização específica. Antes da gravação, conferir novamente slot, estado de atualização, mapeamentos, tamanhos, montagem e hashes. Preservar o par de recuperação.

## English

**Local preparation passed. The original remains live on the NX809J.** The corrected variant was built, signed as Coding-BR and included in locally verified test and recovery images. No partition was written in this stage.

The driver reads the PMIC ECID and publishes sysfs attributes. The read-only baseline checked attribute format without recording identifiers. Ten attributes had valid format.

The reference checked the parent device pointer after `device_create`. The variant checks the creation result and releases the ID on failure. It completes the regmap read before publishing the attribute, unregisters the device on removal and rolls back class registration if driver registration fails. Aligned copies are used for formatting.

Host tests exercised formatting, seven probe failures, creation and removal, and three initialization paths using a simulated kernel API. Nineteen common CRCs matched and all 20 candidate imports matched the diagnostic symbol table. Imports changed with the fix. Full stock equivalence remains unproven.

The source revision, license and upstream hash are in the [source record](../references/nx809j-qcom-pmic-ecid/SOURCE.md). The variant and image paths are listed above. Kernel acceptance, actual PMIC reads by the variant and kernel trust in the certificate remain untested. A TWRP write and reboot require specific authorization.
