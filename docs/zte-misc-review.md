# zte_misc · Revisão local / Local review

**CRC e KCFI coincidem na compilação local. Instalação pendente.**

**Local CRC and KCFI match. Device installation remains pending.**

[Plano de validação / Validation plan](zte-misc-crc-plan.md) · [Fonte / Source](../drivers/zte_misc/) · [Relatório / Report](../validation/zte-misc-review.json)

## Português

O driver registra callbacks de componentes de energia. O header compartilhado representa uma tabela de 40 bytes com os campos de nome, escrita, leitura, liberação e argumento. A declaração foi inferida por análise binária e comparação com [referência pública Nubia](https://github.com/nubia-8550-kernel/kernel_platform_msm-kernel/blob/8de9d7cd9c27d419b33569e2d0480a40911afb68/include/vendor/common/zte_misc.h#L19-L33).

Os três CRCs e prefixos KCFI coincidem. Os consumidores originais aceitam as versões na comparação local. Os testes de host, sanitizadores e cenários ARM64 em emulação passaram. Os callbacks de dois consumidores reais foram exercitados em emulação.

O build usa símbolos diagnósticos. O vermagic do candidato coincide com o kernel em execução. A duração dos callbacks, a concorrência e o comportamento físico continuam pendentes. Nenhum módulo foi instalado nesta etapa.

## English

The driver registers callbacks for power components. The shared header represents a 40-byte table with name, write, read, release and argument fields. Binary analysis and a [public Nubia reference](https://github.com/nubia-8550-kernel/kernel_platform_msm-kernel/blob/8de9d7cd9c27d419b33569e2d0480a40911afb68/include/vendor/common/zte_misc.h#L19-L33) informed the declaration.

All three CRCs and KCFI prefixes match. Original consumer versions pass the local comparison. Host tests, sanitizers and selected ARM64 emulation scenarios passed, including callbacks from two real consumers.

The build uses diagnostic symbols. Candidate vermagic matches the running kernel. Callback lifetime, concurrency and physical behavior remain unverified. No modules were installed in this step.

## Evidências / Evidence

- [Versões / Versions](../validation/zte-misc-current-versions.json)
- [KCFI](../validation/zte-misc-current-kcfi.json)
- [Dependências / Dependencies](../validation/zte-misc-current-dependencies.json)
- [Emulação / Emulation](../validation/zte-misc-current-emulation.json)
- [Ciclo de vida / Lifetime](zte-misc-callback-lifetime.md)
- [Bateria / Battery](../validation/zte-misc-current-battery.json)
- [Consumidores / Consumers](../validation/zte-misc-current-consumers.json)
- [Identificação da compilação / Build identity](zte-misc-build-identity.md)
- [Revisão anterior / Previous review](../validation/zte-misc-review-before-types.json)

## Compilar / Build

~~~sh
KERNEL_SOURCE=/path/to/kernel KERNEL_OUT=/path/to/build \
SYMVERS=/path/to/diagnostic.symvers STOCK=/path/to/zte_misc.ko \
OUT=/tmp/zte-misc-review-new tools/build_zte_misc_review.sh
python3 tests/run_host.py
~~~

Consulte o plano para os limites e a ordem de validação. / See the plan for limitations and validation order.

## Emulação local / Local emulation

Os binários de referência ficam locais. Instale as dependências em um ambiente virtual e use os caminhos dos módulos coletados e do candidato compilado. / Keep reference binaries local. Install dependencies in a virtual environment and use paths to the collected modules and built candidate.

~~~sh
python3 -m venv /tmp/zte-misc-venv
/tmp/zte-misc-venv/bin/pip install -r tools/requirements-zte-misc-emulation.txt
/tmp/zte-misc-venv/bin/python tools/test_zte_misc_arm64.py \
  --stock "$STOCK" --candidate "$CANDIDATE"
/tmp/zte-misc-venv/bin/python tools/test_zte_misc_consumers_arm64.py \
  --stock "$STOCK" --candidate "$CANDIDATE" --zlog "$ZLOG" --policy "$POLICY"
/tmp/zte-misc-venv/bin/python tools/check_zte_misc_kcfi.py \
  --stock "$STOCK" --candidate "$CANDIDATE"
/tmp/zte-misc-venv/bin/python tools/check_zte_misc_dependency_versions.py \
  --stock "$STOCK" --candidate "$CANDIDATE" \
  --consumer "$POLICY" --consumer "$ZLOG" --consumer "$BATTERY"
~~~

Para comparar a bateria com o binário original / To compare battery paths with the original binary

~~~sh
/tmp/zte-misc-venv/bin/python tools/test_zte_misc_battery_arm64.py \
  --stock "$STOCK" --candidate "$CANDIDATE"
~~~

Os valores de resistência injetados exercitam os limites da tabela e são sintéticos. / Injected resistance values exercise table boundaries and are synthetic.
