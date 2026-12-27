# qti-ocp-notifier · Sources / Fontes

[Qualcomm OCP notifier](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/drivers/regulator/qti-ocp-notifier.c), [regulator internal header](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/drivers/regulator/internal.h) and [IPC logging header](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/include/linux/ipc_logging.h) at `72e3d31ff9df3fab362070468bb2d15961610fb5`.

- `qti-ocp-notifier.c` GPL-2.0-only, blob `681a344af83608b8e04fa770848c1103f9a46332`, SHA-256 `6878b3ba6a38cbce82252e068ec255e73a6c6c4fc534e238a59969658b04fa37`
- `internal.h` GPL-2.0-or-later, blob `fb4433068d2980458f2779fb344f95079edefd81`, SHA-256 `2d67df8c46778f82a339d16e7bc137c01cfe357dfbe187c5891a578c4dda0094`
- `ipc_logging.h` GPL-2.0-only, blob `1f2ce20f1992077f3cbde44b4e178e4920c67bd1`, SHA-256 `bd844816a83ec14c872fa3cfe74f4f1c906ea81a27f255b20c6e3bf36d76fd72`

The candidate adapts the platform removal callback to the prepared kernel's void return. The standalone build enables IPC logging declarations. The internal regulator header is used for the private fields accessed by the original module. [Candidate](../../drivers/qti-ocp-notifier/) · [Patch](changes.patch) · [Symbol map](symbol-map.json).

O candidato adapta o retorno da função de remoção e habilita as declarações de logging na compilação isolada. O cabeçalho interno fornece os campos privados acessados pelo módulo original.

Stock SHA-256 `16eef5c5326f6ca780a9effa8c5f8b914e7322758a10afd60e27eff3038e0915`.
