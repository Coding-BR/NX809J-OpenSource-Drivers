package dev.nx809j.lab;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.util.Log;

public final class BootReceiver extends BroadcastReceiver {
    @Override public void onReceive(Context context, Intent intent) {
        String action = intent.getAction();
        if (!Intent.ACTION_BOOT_COMPLETED.equals(action) &&
            !Intent.ACTION_MY_PACKAGE_REPLACED.equals(action)) return;
        BootDiagnostics.record(context, action, "received");
        try {
            Intent service = new Intent(context, LabService.class);
            if (Build.VERSION.SDK_INT >= 26) context.startForegroundService(service);
            else context.startService(service);
            BootDiagnostics.record(context, action + "_start", "requested");
        } catch (RuntimeException e) {
            BootDiagnostics.record(context, action + "_start", e.getClass().getSimpleName());
            Log.e("NX809JLab", "Unable to start diagnostic service", e);
        }
    }
}
