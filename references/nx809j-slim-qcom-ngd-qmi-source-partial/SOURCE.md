# SLIMbus NGD com cabeçalho QMI / with QMI header

A base do controlador e as origens estão em [SLIMbus NGD](../nx809j-slim-qcom-ngd-source-partial/SOURCE.md). Esta variante inclui primeiro o [cabeçalho QMI de PDR](../nx809j-pdr-interface/SOURCE.md), cuja disposição é compatível com o provedor QMI do módulo original. O [manifesto](sources.json) fixa o cabeçalho e os demais arquivos. A diferença de disposição afetava o deslocamento de `qmi_txn.completion`.

The controller origins are documented in the linked SLIMbus record. This variant includes the PDR QMI header, whose layout matches the original QMI provider. The manifest pins the header and other inputs. The previous layout differed in the offset of `qmi_txn.completion`.
