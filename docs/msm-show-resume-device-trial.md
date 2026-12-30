# msm_show_resume_irq · Ensaio no NX809J / NX809J trial

## Português

**Ativo com assinatura de teste Coding-BR.** O Android iniciou no slot A com SELinux enforcing. O SHA-256 do arquivo, o Build ID em execução e os hashes das partições coincidem com a candidata. O dispositivo de plataforma está vinculado e o atributo `cpufreezer/unfreezer/state` está disponível.

Foi feita uma sequência de tela desligada e ligada via USB. O aparelho passou de DOZE para OFF e ON e voltou a DOZE. O Android permaneceu acessível. Essa sequência não comprova suspensão profunda, execução de MMIO ou entrega dos hooks. A concorrência e o comportamento completo na retomada permanecem sem validação.

## English

**Live with the Coding-BR test signature.** Android booted on slot A with SELinux enforcing. The file SHA-256, running Build ID and partition hashes match the candidate. The platform device is bound and the `cpufreezer/unfreezer/state` attribute is available.

A USB-connected screen off/on cycle went from DOZE through OFF and ON back to DOZE. Android remained accessible. This does not establish deep suspend, MMIO execution or hook delivery. Concurrency and full resume behavior remain unverified.

## Comparação e gravação / Comparison and write

Duas compilações locais foram idênticas. Os 41 CRCs originais coincidiram e seis imports adicionais foram gerados das fontes do kernel. Os 12 prefixos KCFI compartilhados identificáveis coincidiram. Passaram 906 casos simulados e 12 de ciclo de vida. O runtime normalizado difere do original. A assinatura CMS usa certificado local.

Com autorização específica, o TWRP verificou as pré-condições e gravou somente `vendor_dlkm_a` e `vbmeta_a`. A leitura confirmou os hashes. O par anterior está em `.build/msm-resume-prepared/recovery/`. A restauração não foi necessária. / Only the named partitions were written and read back. Rollback was not needed.

## Evidências / Evidence

[Identidade e vínculo](../validation/msm-show-resume-device-result.json) · [Tela](../validation/msm-show-resume-screen-cycle.json) · [Gravação](../validation/msm-show-resume-trial-write.json) · [Imagens](../validation/msm-show-resume-image-preflight.json) · [Assinatura](../validation/msm-show-resume-signed-trial.json) · [Certificado público](../certificates/coding-br-msm-show-resume-trial.pem) · [Revisão](msm-show-resume-source-abi.md)

Os scripts [de gravação](../tools/write_msm_show_resume_trial.sh) e [de restauração](../tools/restore_msm_show_resume_trial.sh) verificam os hashes e não reiniciam o aparelho. Uma interrupção física pode exigir entrada manual no TWRP.
