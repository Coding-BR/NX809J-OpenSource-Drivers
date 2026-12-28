# Q6V5 PAS · Fontes / Sources

A base usada é o kernel público OnePlus SM8850, revisão `d56830f69fa7cdda22716d65c8a7c89848938cf2`. A candidata contém o código do módulo e os cabeçalhos necessários. As cópias originais do módulo e de `qcom_common.h` estão nesta pasta. As alterações constam em [kernel-6.12-adaptation.patch](kernel-6.12-adaptation.patch) e [qcom-common-adaptation.patch](qcom-common-adaptation.patch).

The public OnePlus SM8850 kernel is the source used. The original module and `qcom_common.h` are preserved here. The patches record the changes. The retry count was adjusted from 200 to 50 based on stock disassembly. The Oplus-only minidump feature was disabled for comparison.

Os arquivos `review-qcom_scm.c` e `review-mdt_loader.c` foram consultados para examinar as declarações dos provedores. Não foram incorporados ao módulo. / These files were reviewed for provider declarations and are not part of the module.

[sources.json](sources.json) registra URLs, revisão, licenças, hashes e caminhos locais para cada arquivo usado ou consultado. / It records URLs, revision, licenses, hashes and local paths for each used or reviewed file.
