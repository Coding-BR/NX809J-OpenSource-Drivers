# Q6V5 · Fonte e tentativa parcial / Source and partial trial

A base é o arquivo público OnePlus SM8850 em `d56830f69fa7cdda22716d65c8a7c89848938cf2`. [sources.json](sources.json) registra caminhos, licença, revisão e hashes. O original está preservado. [nx809j-trial.patch](nx809j-trial.patch) registra as alterações no C feitas para explorar os marcadores e a integração ZLOG observados no binário do NX809J. [header-adaptation.patch](header-adaptation.patch) registra o ajuste do tempo de ping. O cabeçalho comum usa a adaptação documentada em [Q6V5 PAS](../nx809j-q6v5-pas/SOURCE.md). O cabeçalho ZLOG é a [reconstrução local](../../drivers/zlog_common/zlog_common.h).

The public OnePlus SM8850 file is the base. The original is preserved and the patch records the exploratory changes based on the NX809J binary. The common header uses the Q6V5 PAS adaptation. The ZLOG header is the local reconstruction. This trial remains incomplete and must not be loaded.
