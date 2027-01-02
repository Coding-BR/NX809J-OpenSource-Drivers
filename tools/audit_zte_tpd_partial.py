#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit the scoped results. A passing check still requires driver review."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from audit_zte_power_supply_abi import sha256, versions, elf_exports
from audit_offline_candidate import build_id, run

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'references/nx809j-zte-tpd'
SUITES = {'resets': 8, 'workers': 10, 'edge': 200, 'gestures': 281, 'charger': 182, 'queues': 3, 'spi-layout': 13, 'spi-power': 36, 'spi-probe': 10, 'spi-transfer': 48, 'v1-read': 11, 'v1-write': 395, 'v1-read-message': 3190, 'v1-limits': 1728, 'ioctls': 44, 'tcm-reset': 768, 'tcm-command': 2304, 'reports': 17712, 'disconnect': 1920}
SUITES['isr'] = 972
SUITES['lcd-state'] = 108
SUITES['cdev-open'] = 1440
SUITES['cdev-release'] = 1440
SUITES['cdev-remove'] = 640
SUITES['cdev-read-write'] = 96
SUITES['cdev-create'] = 36
SUITES['uevent'] = 256
SUITES['test-cmd'] = 320
SUITES['fwupgrade-store'] = 320
SUITES['trx-selftest'] = 576
SUITES['frame-bounds'] = 5120
SUITES['frame-selftests'] = 3456
SUITES['touch-edges'] = 576
SUITES['touch-parser'] = 53064
SUITES['touch-callbacks'] = 560
SUITES['cfi-callbacks'] = 408
SUITES['active-objects'] = 11760
SUITES['flash-chunks'] = 17496
SUITES['touch-events'] = 5120
SUITES['ioctl-app-buffer'] = 8192
SUITES['ioctl-queue'] = 2304
SUITES['ioctl-send'] = 216
SUITES['ioctl-wait'] = 80
SUITES['cdev-clear'] = 35
SUITES['process-reports'] = 6490
SUITES['cdev-mutex-layout'] = 24
SUITES['delta-show'] = 320
SUITES['preserve-config'] = 6180
SUITES['fw-image-parser'] = 2971
SUITES['fw-update-decision'] = 4864
SUITES['dev-probe'] = 11
SUITES['probe-state'] = 52
SUITES['platform-probe'] = 10
SUITES['probe-dt'] = 264
SUITES['probe-resources'] = 120
SUITES['probe-tail'] = 4
SUITES['tcm-remove'] = 5377
SUITES['tcm-allocate'] = 2016
SUITES['v1-detect'] = 1080
SUITES['sysfs-debug'] = 384
SUITES['sysfs-reset'] = 11520
SUITES['game-recovery'] = 432
SUITES['suspend'] = 3072
SUITES['wait-report'] = 20088
SUITES['flash-access'] = 2736
SUITES['panel-register'] = 27
SUITES['panel-select'] = 159
SUITES['flash-caller'] = 3650
SUITES['flash-readers'] = 2600
SUITES['flash-area-caller'] = 386
SUITES['flash-erase'] = 3459
SUITES['flash-update-mtp'] = 582
SUITES['flash-update-lockdown'] = 775
SUITES['flash-firmware'] = 966
SUITES['flash-update-cs'] = 773
SUITES['flash-check-block'] = 12674
SUITES['flash-write'] = 3243
SUITES['flash-read-boot'] = 1922
SUITES['update-block'] = 774
SUITES['flash-mtp-config'] = 3076
SUITES['flash-boot-cs-config'] = 286
SUITES['read-area'] = 1426
SUITES['flash-data-readers'] = 1740
SUITES['power'] = 138
SUITES['raw-read'] = 9216
SUITES['raw-write'] = 13824
SUITES['buffer-copy'] = 28416
SUITES['buffer-copy-second'] = 28416
SUITES['buffer-copy-legacy'] = 28416
SUITES['buffer-copy-legacy-zero'] = 28416
SUITES['buffer-copy-legacy-one'] = 28416
SUITES['buffer-alloc'] = 1776
SUITES['buffer-alloc-fixed'] = 1944
SUITES['buffer-lock'] = 1024
SUITES['buffer-unlock'] = 1024
SUITES['buffer-unlock-second'] = 1024
SUITES['static-config'] = 34994
SUITES['set-static-config'] = 1442
SUITES['dynamic-config'] = 3892
SUITES['play-game'] = 432
SUITES['report-rate'] = 360
SUITES['touch-levels'] = 2592
SUITES['display-rotation'] = 1000
SUITES['set-touch-report'] = 10370
SUITES['clear-command'] = 8
SUITES['bounds'] = 1728
SUITES['partition-names'] = 33
SUITES['predict-charger'] = 256
SUITES['config-id'] = 120
SUITES['config-flow'] = 2304
SUITES['device-id'] = 280
SUITES['build-id'] = 17280
SUITES['app-info'] = 6912
SUITES['info-queries'] = 10368
SUITES['identify'] = 5184
SUITES['rw-size'] = 27648
SUITES['parse-idinfo'] = 714
SUITES['terminate'] = 160
SUITES['pal-memory'] = 44
SUITES['frame-data'] = 240
SUITES['trx-bits'] = 84736
SUITES['trx-array'] = 640
SUITES['lowpwr-gesture'] = 2400
SUITES['startup-work'] = 540
SUITES['helper-work'] = 1152
SUITES['remove'] = 192
SUITES['shutdown'] = 3
SUITES['input-setup'] = 2304
SUITES['ufp-queue'] = 5
SUITES['connect'] = 115
SUITES['app-fw'] = 2304
SUITES['connect-queue-failure'] = 12
SUITES['gesture-settings'] = 648
SUITES['open-settings'] = 60
SUITES['level-wrappers'] = 4320
SUITES['level-reads'] = 2160
SUITES['setting-writes'] = 288
SUITES['gesture-writes'] = 216
SUITES['game-partition-write'] = 12
SUITES['display-setting'] = 36
SUITES['finger-lock'] = 168
SUITES['shared-gesture'] = 40
SUITES['free-input-flags'] = 12
SUITES['ufp-events'] = 256
SUITES['cover-writes'] = 84
SUITES['cover-reads'] = 648
SUITES['state-reads'] = 1215
SUITES['headset-write'] = 72
SUITES['module-info'] = 2304
SUITES['self-test-io'] = 1728
SUITES['bbat'] = 432
SUITES['protocol-state'] = 1200
SUITES['edge-limit-read'] = 280
SUITES['edge-limit-write'] = 288
SUITES['misc-sysfs'] = 549
SUITES['game-init'] = 433
SUITES['zlog-check'] = 912
SUITES['zlog-notify'] = 4608
SUITES['zlog-register'] = 80
SUITES['zlog-work'] = 72
SUITES['zlog-debug'] = 96
SUITES['report-counted-loops'] = 1200
SUITES['limit-area'] = 18228
SUITES['ghost-area'] = 58782
SUITES['touch-rotation'] = 1728
SUITES['touch-press-state'] = 6000
SUITES['touch-release-state'] = 8000
SUITES['ghost-check'] = 9000
SUITES['ghost-work'] = 256
SUITES['syna-ghost-reset'] = 12
SUITES['typed-getters'] = 3000
SUITES['typed-setters'] = 768
SUITES['level-setters'] = 3528
SUITES['reflash'] = 217
SUITES['panel-callback'] = 288
SUITES['frame-ioctl'] = 864
SUITES['open-release'] = 12
SUITES['sysfs-info'] = 96
SUITES['sysfs-power'] = 1152
SUITES['sysfs-irq'] = 768
SUITES['sysfs-fw-update'] = 864
SUITES['sysfs-dirs'] = 26
SUITES['testing-dirs'] = 14
SUITES['gesture-readers'] = 576
SUITES['typed-level-readers'] = 1584
SUITES['state-readers'] = 2160
SUITES['state-writes'] = 84
SUITES['number-writes'] = 64
SUITES['suspend-command'] = 24
SUITES['noise'] = 288
SUITES['cached-reads'] = 120
SUITES['fw-buffer'] = 123
SUITES['fw-sysfs'] = 432
SUITES['gpio'] = 80
SUITES['shutdown-frame'] = 16
SUITES['probe-status'] = 96
SUITES['sensitivity-command'] = 36
SUITES['power-wrappers'] = 9
SUITES['ghost-debug-read'] = 280
SUITES['ghost-debug-write'] = 40
SUITES['legacy-ioctl'] = 107
SUITES['modern-irq'] = 2880
SUITES['hw-reset-ioctl'] = 4608
SUITES['info-buffer'] = 576
SUITES['config-reply'] = 10368
SUITES['config-apply'] = 1416
SUITES['config-buffer'] = 432
SUITES['queue-wait'] = 112
SUITES['frame-consume'] = 2592
SUITES['send-response'] = 4320
SUITES['send-buffer'] = 864
SUITES['send-message'] = 162
SUITES['ioctl-packet'] = 64
SUITES['get-frame'] = 576
SUITES['frame-copy'] = 360


def functions(path):
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        found = defaultdict(list)
        sections = {}
        for symbol in elf.get_section_by_name('.symtab').iter_symbols():
            if symbol['st_info']['type'] != 'STT_FUNC' or not symbol['st_size']:
                continue
            idx = symbol['st_shndx']
            if idx not in sections:
                sections[idx] = elf.get_section(idx).data()
            start = symbol['st_value']
            found[symbol.name].append(sections[idx][start:start+symbol['st_size']])
    return {k: v[0] for k, v in found.items() if len(v) == 1}, sorted(k for k, v in found.items() if len(v) != 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('stock', 'candidate', 'reports'):
        parser.add_argument('--' + arg, type=Path, required=True)
    args = parser.parse_args()
    files = (args.stock, args.candidate)
    layout = json.loads((REF / 'layout-migration.json').read_text())
    reference = json.loads((REF / 'device.json').read_text())
    hashes = dict(stock_sha256=sha256(args.stock), candidate_sha256=sha256(args.candidate))
    checks = {'stock_reference': hashes['stock_sha256'] == layout['stock_sha256'] == reference['installed_sha256']
              and build_id(args.stock) == reference['running_build_id']}
    imports = [versions(p, '--show-modversions') for p in files]
    exports = [versions(p, '--show-exports') for p in files]
    callbacks = {x['callback'] for x in layout['accesses'] if 'callback' in x}
    names = exports[0].keys() | exports[1].keys()
    old, new = (elf_exports(p, names | callbacks) for p in files)

    def prefix(name):
        return bool(old[name] and new[name] and old[name]['kcfi'] and old[name]['kcfi'] == new[name]['kcfi'])

    evidence = json.loads((REF / 'power-imports.json').read_text())['imports']
    extras = {k: v for k, v in imports[1].items() if k not in imports[0]}
    checks.update(imports=len(imports[0]) == 153 and imports[0].items() <= imports[1].items(),
                  power_imports=extras == {k: v['crc'] for k, v in evidence.items()},
                  exports=len(names) == 5 and exports[0] == exports[1],
                  export_types=all(prefix(n) and old[n] == new[n] for n in names),
                  callback_types=len(callbacks) == 38 and all(prefix(n) for n in callbacks))
    providers = [sorted(run('modinfo', '-F', 'depends', str(p)).split(',')) for p in files]
    checks['providers'] = providers[0] == providers[1] == sorted(set(reference['owners'].values()))
    a, adup = functions(args.stock)
    b, bdup = functions(args.candidate)
    common = sorted(a.keys() & b.keys())
    checks['all_unique_stock_functions_present'] = a.keys() <= b.keys()
    focus = sorted(names | {'ghost_check_reset', 'point_report_reset', 'edge_long_press_up', 'tpd_touch_report'})
    checks['reset_code'] = all(a[n] == b[n] for n in ('ghost_check_reset', 'tpd_clean_all_event'))
    tests = {}
    for suite, count in SUITES.items():
        result = json.loads((args.reports / f'zte-tpd-{suite}.json').read_text())
        checks[suite] = (result['match'] is True and result['device_access'] is False and
                         result['passed'] == result['case_count'] == count and
                         all(result[k] == v for k, v in hashes.items()))
        if suite == 'protocol-state':
            checks['protocol_state_callbacks'] = (result.get('cfi_trap_cases') == 72 and
                                                  result.get('modeled_calls') == 434)
        if suite == 'level-setters':
            checks['level_setter_callbacks'] = (result.get('callback_cases') == 560 and
                len(result.get('cases', {})) == 7 and set(result['cases'].values()) == {504})
        if suite == 'typed-setters':
            checks['typed_setter_coverage'] = (len(result.get('cases', {})) == 7 and
                result['cases'].get('tpd_set_one_key') == 192 and
                sum(result['cases'].values()) == 768)
        if suite == 'typed-getters':
            checks['typed_getter_coverage'] = (len(result.get('cases', {})) == 15 and
                set(result['cases'].values()) == {200})
        if suite == 'ghost-work':
            checks['ghost_work_callback_and_cfi'] = (result.get('cfi_traps') == 20 and
                                                     result.get('callbacks') == 20)
        if suite == 'ghost-check':
            coverage = result.get('coverage', {})
            checks['ghost_check_paths'] = (set(coverage) == {'allocation_failure', 'single_detected',
                'multi_detected', 'not_detected'} and all(n > 0 for n in coverage.values()) and
                sum(coverage.values()) == count)
        if suite == 'touch-release-state':
            checks['touch_release_gesture_and_queue_coverage'] = result.get('coverage') == {
                'queue_delay_500': 276, 'double_tap=true': 162,
                'single_tap=true': 535, 'queue_delay_13': 59}
        if suite == 'edge-limit-write':
            checks['edge_limit_keyword_table'] = result.get('keyword_table_verified') is True
        if suite == 'misc-sysfs':
            checks['misc_sysfs_callbacks'] = result.get('cases') == {
                'display_rotation_show': 180, 'tp_game_partition_read': 180,
                'get_finger_lock_flag': 180, 'tpd_test_cmd_show': 1,
                'tp_BBAT_test_write': 4, 'tp_test_write': 4}
        if suite == 'game-init':
            checks['game_init_callbacks'] = (result.get('callback_cases') == 72 and
                result.get('cases') == {'tpd_set_play_game': 432, 'tpd_init_tpinfo': 1})
        if suite == 'zlog-notify':
            delivered = result.get('delivered_by_event', {})
            checks['zlog_notify_delivery'] = (set(delivered) == {str(i) for i in range(1, 19)}
                and sum(delivered.values()) == 2192 and result.get('suppressed') == 2416)
        if suite == 'zlog-register':
            checks[suite] = (result['match'] is False and result['device_access'] is False
                and result['passed'] == result['case_count'] == count
                and result.get('exact_matches') == 70
                and result.get('initialization_differences') == 10
                and result.get('unexpected_differences') == 0
                and all(result[k] == v for k, v in hashes.items()))
        if suite == 'zlog-work':
            checks['zlog_work_lifecycle'] = result.get('cases') == {
                'tpd_zlog_init': 24, 'zlog_register_work': 24, 'zlog_register_work_deinit': 24}
        if suite == 'zlog-debug':
            checks['zlog_debug_coverage'] = (result.get('write_cases') == 66
                and result.get('read_cases') == 30 and result.get('notification_cases') == 15)
        if suite == 'bbat':
            checks['bbat_callbacks_and_cfi'] = (result.get('callback_cases') == 48 and
                                                 result.get('cfi_trap_cases') == 48)
        if suite == 'self-test-io':
            checks['self_test_io_callbacks_and_cfi'] = (result.get('callback_cases') == 135 and
                                                          result.get('cfi_trap_cases') == 135)
        if suite == 'headset-write':
            checks['headset_write_callbacks_and_cfi'] = (result.get('callback_cases') == 6 and
                                                          result.get('cfi_trap_cases') == 6)
        if suite == 'module-info':
            checks['module_info_callbacks_and_bounds'] = (result.get('callback_cases') == 384 and
                                                           result.get('cfi_trap_cases') == 384 and
                                                           result.get('overflow_cases') == 99)
        if suite == 'state-reads':
            checks['state_read_callbacks_and_cfi'] = (result.get('callback_cases') == 135 and
                                                     result.get('cfi_trap_cases') == 135)
        if suite == 'cover-reads':
            checks['cover_read_callbacks_and_cfi'] = (result.get('callback_cases') == 72 and
                                                     result.get('cfi_trap_cases') == 72)
        if suite == 'cover-writes':
            checks['cover_write_callbacks_and_cfi'] = (result.get('callback_cases') == 12 and
                                                      result.get('cfi_trap_cases') == 12)
        if suite == 'probe-resources':
            checks[suite] = (result['match'] is False and result['device_access'] is False and
                             result['passed'] == result['case_count'] == count and
                             result['exact_matches'] == 100 and
                             result['intentional_differences'] == 20 and
                             result['unexpected_differences'] == 0 and
                             all(result[k] == v for k, v in hashes.items()))
        if suite == 'probe-tail':
            checks[suite] = (result['match'] is False and result['device_access'] is False and
                             result['passed'] == result['case_count'] == count and
                             result['exact_matches'] == 2 and result['cleanup_differences'] == 2 and
                             result['unexpected_differences'] == 0 and
                             all(result[k] == v for k, v in hashes.items()))
        if suite == 'sysfs-debug':
            checks['sysfs_debug_cleanup_reviewed'] = result.get('intentional_cleanup_cases') == 4
        if suite == 'game-recovery':
            checks['game_recovery_null_hardware_guard'] = result.get('null_hardware_safety_cases') == 4
        if suite == 'suspend':
            checks['suspend_invalid_object_guard'] = result.get('invalid_object_safety_cases') == 3
        if suite == 'wait-report':
            checks['wait_report_transport_guard'] = result.get('null_transport_safety_cases') == 1
        if suite == 'flash-access':
            checks['flash_access_input_guard'] = result.get('invalid_input_safety_cases') == 4
        if suite == 'panel-register':
            checks['panel_register_input_guard'] = result.get('invalid_input_safety_cases') == 7
        if suite == 'panel-select':
            checks['panel_select_null_device_guard'] = result.get('null_device_safety_cases') == 1
        if suite == 'tcm-command':
            checks['tcm_command_transport_guards'] = result.get('invalid_transport_guard_cases') == 3
        if suite == 'v1-read-message':
            checks['v1_read_message_chunk_guard'] = result.get('invalid_chunk_guards_passed') == 1
            checks['v1_read_message_prediction_bounds'] = (
                result.get('guarded_overread_differences') == 12 and
                result.get('guarded_lock_differences') == 39 and
                result.get('exact_matches') == count - 12 - 39)
        if suite in ('cdev-open', 'cdev-release'):
            checks[suite + '_invalid_input_guards'] = result.get('invalid_input_guards_passed') == 3
        if suite == 'uevent':
            checks['uevent_input_guards'] = result.get('invalid_input_guards_passed') == 6
        if suite == 'cdev-create':
            checks['cdev_create_input_guards'] = result.get('invalid_input_guards_passed') == 2
        if suite == 'cdev-read-write':
            checks['cdev_read_write_input_guards'] = result.get('invalid_input_guards_passed') == 2
        if suite == 'test-cmd':
            checks['test_cmd_invalid_input_guards'] = result.get('invalid_input_guards_passed') == 3
        if suite == 'touch-edges':
            checks['touch_capture_bounds'] = all(str(n) in result.get('copy_lengths', {}) for n in (0, 1, 204799, 204800))
        if suite == 'flash-chunks':
            checks['flash_chunk_coverage'] = result.get('coverage') == {
                'multi_chunk': 640, 'successful_copy': 2544, 'error_return': 14952}
        if suite == 'active-objects':
            checks['active_contact_coverage'] = (result.get('verified_contacts') == 8064 and
                                                  result.get('boundary_cases') == 9408)
        if suite == 'cfi-callbacks':
            checks['registered_cfi_coverage'] = (len(result.get('callbacks_by_function', {})) == 9 and
                                                 len(result.get('traps_by_function', {})) == 9)
        if suite == 'touch-callbacks':
            checks['touch_callback_cfi_coverage'] = (result.get('callback_cases') == 140 and
                                                     result.get('cfi_trap_cases') == 140)
        if suite == 'touch-parser':
            checks['touch_parser_output'] = result.get('output_written_cases', 0) > 0
        if suite == 'touch-events':
            checks['touch_event_services'] = all(result.get('observed_services', {}).get(k, 0) > 0 for k in ('__wake_up', 'input_event', 'tpd_touch_press', 'kobject_uevent_env'))
        if suite == 'ioctl-app-buffer':
            checks['ioctl_app_buffer_services'] = all(result.get('observed_services', {}).get(k, 0) > 0 for k in ('device', 'alloc', 'free', 'copy_payload'))
        if suite == 'ioctl-queue':
            checks['ioctl_queue_services'] = all(result.get('observed_services', {}).get(k, 0) > 0 for k in ('duplicate', 'payload', 'trap'))
        if suite == 'ioctl-send':
            checks['ioctl_send_command_path'] = result.get('commands_exercised', 0) > 0
        if suite == 'ioctl-wait':
            checks['ioctl_wait_coverage'] = result.get('coverage_complete') is True
        if suite == 'cdev-clear':
            checks['cdev_clear_free_path'] = result.get('free_path_exercised') is True
        if suite == 'reports':
            checks['report_node_cleanup'] = result.get('intentional_node_cleanup_cases') == 672
        if suite == 'process-reports':
            checks['process_reports_failure_cleanup'] = result.get('failure_path_checks') == 10 and result.get('intentional_node_cleanup_cases') == 2
        if suite == 'cdev-mutex-layout':
            checks['cdev_mutex_storage'] = result.get('mutex_sizes') == dict.fromkeys(
                ('qword_31668', 'qword_316A0', 'qword_316D0'), 48)
        if suite == 'delta-show':
            checks['delta_show_safety_guards'] = result.get('invalid_input_guards_passed') == 8
        if suite == 'preserve-config':
            checks['preserve_config_safety_guards'] = result.get('invalid_input_guards_passed') == 7
        if suite == 'fw-image-parser':
            checks['fw_parser_input_guards'] = result.get('invalid_input_guards_passed') == 7
        if suite == 'fw-update-decision':
            checks['fw_update_input_guards'] = result.get('invalid_input_guards_passed') == 2
        if suite == 'trx-selftest':
            checks['trx_selftest_input_guards'] = result.get('invalid_input_guards_passed') == 2
        if suite == 'fwupgrade-store':
            checks['fwupgrade_freed_pointer_guard'] = result.get('freed_pointer_cleared_cases') == 24
        if suite == 'v1-write':
            checks['v1_write_safety_guards'] = (result.get('safety_guards_passed') == 5 and
                                                bool(result.get('stock_excess_stores')))
        if suite == 'flash-data-readers':
            checks['flash_data_readers_boot_guard'] = result.get('missing_boot_guard_cases') == 1
        if suite == 'flash-boot-cs-config':
            checks['flash_boot_cs_input_guards'] = result.get('input_guard_cases') == 3
        if suite == 'flash-mtp-config':
            checks['flash_mtp_config_null_guards'] = result.get('null_input_guard_cases') == 2
        if suite == 'flash-read-boot':
            checks['flash_read_boot_safety'] = result.get('safety_cases') == 2
        if suite == 'flash-check-block':
            checks['flash_check_block_safety'] = result.get('safety_cases') == 2
        if suite == 'flash-update-cs':
            checks['flash_update_cs_safety'] = result.get('safety_cases') == 5
        if suite == 'flash-update-lockdown':
            checks['flash_update_lockdown_safety'] = result.get('safety_cases') == 2
        if suite == 'flash-update-mtp':
            checks['flash_update_mtp_safety'] = result.get('intentional_safety_cases') == 4
        if suite == 'flash-erase':
            checks['flash_erase_input_guard'] = result.get('invalid_input_safety_cases') == 3
        if suite == 'flash-readers':
            checks['flash_readers_boot_guard'] = result.get('missing_boot_info_guard_cases') == 1
        if suite == 'self-test-io':
            checks['self_test_offset_race_cleanup'] = (result.get('intentional_race_cleanups') == 108
                and result.get('exact_matches') == count - 108)
        if suite == 'finger-lock':
            checks['finger_lock_shared_completion'] = result.get('completions') == 24
            checks['finger_lock_notifications'] = result.get('notifications') == 36
        if suite == 'shared-gesture':
            checks['shared_gesture_waits'] = result.get('waits') == 8
        if suite == 'free-input-flags':
            checks['free_input_shared_flags'] = result.get('marked') == 4
        if suite == 'ufp-events':
            checks['ufp_event_scheduling'] = (result.get('gesture_cases') == 16 and
                                              result.get('stock_uevents') == 360 and
                                              result.get('stock_completions') == 158)
        tests[suite] = result['passed']
    resume_path = args.reports / 'zte-tpd-resume-state.json'
    if resume_path.exists():
        resume = json.loads(resume_path.read_text())
        checks['resume-state'] = (resume['match'] is True and resume['device_access'] is False
            and resume['passed'] == resume['case_count'] == 409
            and all(resume[k] == v for k, v in hashes.items()))
        tests['resume-state'] = resume['passed']
    touch_path = args.reports / 'zte-tpd-touch-boundaries.json'
    if touch_path.exists():
        touch = json.loads(touch_path.read_text())
        checks['touch-boundaries'] = (touch['match'] is True and touch['device_access'] is False
            and touch['passed'] == touch['case_count'] == 486
            and all(touch[k] == v for k, v in hashes.items()))
        tests['touch-boundaries'] = touch['passed']
    flash_path = args.reports / 'zte-tpd-read-flash.json'
    if flash_path.exists():
        flash = json.loads(flash_path.read_text())
        checks['read-flash'] = (flash['match'] is True and flash['device_access'] is False
            and flash['passed'] == flash['case_count'] == 5472
            and flash['multi_chunk_cases'] > 0
            and all(flash[k] == v for k, v in hashes.items()))
        tests['read-flash'] = flash['passed']
    boot_path = args.reports / 'zte-tpd-read-boot-layout.json'
    if boot_path.exists():
        boot = json.loads(boot_path.read_text())
        checks['read-boot-layout'] = (boot['match'] is True and boot['device_access'] is False
            and boot['passed'] == boot['case_count'] == 3360 and boot['read_cases'] > 0
            and all(boot[k] == v for k, v in hashes.items()))
        tests['read-boot-layout'] = boot['passed']
    bits_path = args.reports / 'zte-tpd-report-bits.json'
    if bits_path.exists():
        bits = json.loads(bits_path.read_text())
        checks['report-bits'] = (bits['match'] is True and bits['device_access'] is False
            and bits['passed'] == bits['case_count'] == 6720
            and all(bits[k] == v for k, v in hashes.items()))
        tests['report-bits'] = bits['passed']
    fields_path = args.reports / 'zte-tpd-report-fields.json'
    if fields_path.exists():
        fields = json.loads(fields_path.read_text())
        checks['report-fields'] = (fields['match'] is True and fields['device_access'] is False
            and fields['passed'] == fields['case_count'] == 27120 and fields['loop_cases'] == 240
            and all(fields[k] == v for k, v in hashes.items()))
        tests['report-fields'] = fields['passed']
    global_path = args.reports / 'zte-tpd-report-global-fields.json'
    if global_path.exists():
        global_fields = json.loads(global_path.read_text())
        checks['report-global-fields'] = (global_fields['match'] is True and global_fields['device_access'] is False
            and global_fields['passed'] == global_fields['case_count'] == 43720
            and all(global_fields[k] == v for k, v in hashes.items()))
        tests['report-global-fields'] = global_fields['passed']
    special_path = args.reports / 'zte-tpd-report-special.json'
    if special_path.exists():
        special = json.loads(special_path.read_text())
        checks['report-special'] = (special['match'] is True and special['device_access'] is False
            and special['passed'] == special['case_count'] == 43776
            and all(special[k] == v for k, v in hashes.items()))
        tests['report-special'] = special['passed']
    normalized = json.loads((args.reports / 'zte-tpd-functions.json').read_text())
    comparator = json.loads((args.reports / 'zte-tpd-function-comparator-test.json').read_text())
    checks['function_comparison_evidence'] = (
        all(normalized[k] == v for k, v in hashes.items()) and normalized['device_access'] is False
        and normalized['matching_normalized_names'] == len(normalized['matching_names'])
        and normalized['match'] == (not any(normalized[k] for k in ('stock_only', 'candidate_only', 'different'))))
    checks['function_comparator_test'] = (
        comparator['stock_sha256'] == hashes['stock_sha256'] and comparator['match'] is True
        and comparator['repeatable'] is True and comparator['changed_instruction_detected'] is True
        and comparator['device_access'] is False)
    signed = bool(run('modinfo', '-F', 'signer', str(args.candidate)))
    report = dict(status='REVIEW_REQUIRED', **hashes, stock_build_id=build_id(args.stock),
                  candidate_build_id=build_id(args.candidate), checks=checks, offline_cases=tests,
                  device_tested=False, approved_for_installation=False, signed=signed,
                  normalized_functions={k: normalized[k] for k in (
                      'stock_names', 'candidate_names', 'stock_symbols', 'candidate_symbols',
                      'matching_normalized_names', 'match')},
                  vermagic=[run('modinfo', '-F', 'vermagic', str(p)) for p in files],
                  stock_and_candidate_providers=providers, diagnostic_imports=list(map(len, imports)),
                  additional_imports=extras,
                  exports={n: dict(stock=exports[0].get(n), candidate=exports[1].get(n),
                                   stock_type=old[n], candidate_type=new[n]) for n in sorted(names)},
                  callbacks={n: dict(stock=old[n]['kcfi'], candidate=new[n]['kcfi']) for n in sorted(callbacks)},
                  raw_code=dict(unique_stock_names=len(a), unique_candidate_names=len(b),
                                duplicate_names_excluded=[adup, bdup], shared=len(common),
                                identical=sum(a[n] == b[n] for n in common),
                                different=[n for n in common if a[n] != b[n]],
                                selected={n: dict(stock_length=len(a[n]), candidate_length=len(b[n]),
                                                  equal=a[n] == b[n]) for n in focus}),
                  limitations=['Import versions come from the diagnostic table.',
                               'Raw bytes do not account for relocations or establish behavioral equivalence.',
                               'Callback KCFI prefixes are not a complete layout or call audit.',
                               'SPI, interrupts, firmware, power transitions and latency need review.'])
    print(json.dumps(report, indent=2))
    if not all(checks.values()):
        raise SystemExit('Failed: ' + ', '.join(k for k, ok in checks.items() if not ok))


if __name__ == '__main__':
    main()
