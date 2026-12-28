# hvc_gunyah · Fontes / Sources

A base vem do [kernel Crisp](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/tty/hvc/hvc_gunyah.c), revisão `e3790eee85fb8ebee9df53b6fe198980b5a76467`. Os cabeçalhos Gunyah usados vêm da mesma revisão. O cabeçalho QTVM e a interface HVC vêm do ambiente do kernel 6.12. Os avisos de direitos autorais foram preservados.

The base comes from the [Crisp kernel](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/tty/hvc/hvc_gunyah.c), revision `e3790eee85fb8ebee9df53b6fe198980b5a76467`. The Gunyah headers used come from the same revision. The QTVM header and HVC interface come from the 6.12 kernel environment. Copyright notices are preserved.

[Hashes](sources.json) · [Adaptações / Adaptations](kernel-6.12-adaptation.patch)

As alterações alinham as assinaturas HVC e as notificações QTVM. A ordem das definições e a prioridade foram comparadas com o ELF original. O [Makefile público do provedor](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/virt/gunyah/Makefile) agrupa `gh_rm_core` e `gh_rm_iface` em `gh_rm_drv`. Os oito símbolos importados constam dos arquivos [core](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/virt/gunyah/gh_rm_core.c) e [iface](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/virt/gunyah/gh_rm_iface.c).

Changes align HVC signatures and QTVM notifications. Definition order and priority were compared with the original ELF. The public provider Makefile groups `gh_rm_core` and `gh_rm_iface` into `gh_rm_drv`. The eight imports are exported by the linked core and interface files. The original provider binary was unavailable for direct verification. The type probe is for offline comparison only and must never be loaded.
