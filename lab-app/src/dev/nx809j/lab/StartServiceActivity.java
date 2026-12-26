package dev.nx809j.lab;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;

/** ADB bootstrap for devices that block background service starts. No window is displayed. */
public final class StartServiceActivity extends Activity {
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        try {
            startForegroundService(new Intent(this, LabService.class));
        } finally {
            finish();
        }
    }
}
