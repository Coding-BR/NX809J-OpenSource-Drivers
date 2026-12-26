package dev.nx809j.lab;

import android.content.Context;
import android.content.SharedPreferences;
import android.provider.Settings;
import android.util.Log;

/** Local evidence for boot delivery and service startup. */
final class BootDiagnostics {
    static synchronized void record(Context context, String key, String value) {
        try {
            Context storage = context.createDeviceProtectedStorageContext();
            SharedPreferences prefs = storage.getSharedPreferences("boot_diagnostics", Context.MODE_PRIVATE);
            int boot = Settings.Global.getInt(context.getContentResolver(), Settings.Global.BOOT_COUNT, -1);
            prefs.edit().putString(key, value).putInt(key + "_boot", boot)
                .putLong(key + "_time_ms", System.currentTimeMillis()).commit();
            Log.i("NX809JLab", key + " boot=" + boot + " " + value);
        } catch (RuntimeException e) {
            Log.w("NX809JLab", "Unable to record diagnostic", e);
        }
    }
    private BootDiagnostics() { }
}
