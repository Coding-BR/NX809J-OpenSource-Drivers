# MSM GPI · Reconstrução offline / Offline reconstruction

**Atualização / Update** · [Comparação estrita com provedores reconstruídos](strict-provider-upgrades.md). As descrições anteriores abaixo registram o estado histórico. / The descriptions below record the earlier state.

## Português

O `msm_gpi` controla a interface de transferência GPI/GSI usada por periféricos Qualcomm. A candidata usa o código público OnePlus SM8850 na revisão fixada no [registro de origem](../references/nx809j-msm-gpi-source-abi/evidence.json).

Na comparação local, 53/53 funções coincidiram em bytes e chamadas externas diretas. Os 78 CRCs de importação do kernel foram gerados das fontes locais. Outros seis CRCs vieram das exportações compiladas de `qcom_ipc_logging` e `smem`. As 13 exportações coincidiram em CRC e prefixo KCFI, assim como as dependências declaradas.

A comparação normalizada das seções passou com o [mapa de símbolo](../references/nx809j-msm-gpi-source-abi/symbol-map.json). O mapa associa uma chave estática de um byte em `.bss` cujo sufixo numérico gerado mudou entre compilações. As referências de relocação e o restante dos dados comparados coincidem após essa associação.

Os provedores IPC e SMEM foram compilados para conferir suas exportações. Suas implementações completas continuam parcialmente validadas. A candidata permanece sem assinatura e não foi instalada ou testada no aparelho.

## English

`msm_gpi` controls the GPI/GSI transfer interface used by Qualcomm peripherals. The candidate uses the pinned public OnePlus SM8850 source in the [source record](../references/nx809j-msm-gpi-source-abi/evidence.json).

All 53 functions matched in raw bytes and direct external calls. The 78 kernel import CRCs were generated from local sources. Six further CRCs came from compiled `qcom_ipc_logging` and `smem` exports. All 13 exports matched in CRC and KCFI prefix, and declared dependencies matched.

Normalized section comparison passed with the [symbol map](../references/nx809j-msm-gpi-source-abi/symbol-map.json). It associates a one-byte static key in `.bss` whose compiler-generated numeric suffix changed. Relocations and the remaining compared data match after this association.

IPC and SMEM were compiled to verify exports. Their implementations remain partially validated. The candidate is unsigned, uninstalled and untested on the phone.

[Relatório / Report](../validation/msm-gpi-source-abi-candidate.json) · [Funções / Functions](../validation/source-abi/msm-gpi/functions.json) · [Runtime](../validation/source-abi/msm-gpi/runtime.json) · [KCFI](../validation/source-abi/msm-gpi/kcfi.json) · [Provedores / Providers](../validation/source-abi/msm-gpi/boot-providers.json) · [Código / Code](../drivers/msm_gpi/)

## Reprodução / Reproduction

~~~sh
python3 tools/build_source_diagnostic.py --module msm_gpi --reference nx809j-msm-gpi-source-abi \
  --kernel-source /path/kernel_platform/common --kernel-out /path/prepared-kernel-output \
  --stock /path/full_vendor_boot/msm_gpi.ko --provider-directory /path/full_vendor_boot \
  --boot-manifest /path/FULL_VENDOR_BOOT_MANIFEST.json --test-python /path/venv/bin/python3 \
  --output /path/new-output
~~~

Requer Clang Android 19 r536225, Kbuild ARM64, `modprobe` e pyelftools. / Requires Android Clang 19 r536225, ARM64 Kbuild, `modprobe` and pyelftools.
