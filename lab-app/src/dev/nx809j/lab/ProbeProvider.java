package dev.nx809j.lab;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.SystemClock;
import android.os.Handler;
import android.os.HandlerThread;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

/** Read-only snapshot of the isolated gyro probe. No caller-controlled paths or commands. */
public final class ProbeProvider extends ContentProvider {
    private static final Uri GYRO = Uri.parse("content://dev.nx809j.lab.probe/gyro");
    private static final String BASE = "/sys/class/nx809j_sensor_probe/nx809j_probe_gyro/gyro_";
    private static final String[] COLUMNS = {"available", "enable", "x", "y", "z"};
    private long lastRead = -10000;
    private int[] snapshot = {0, 0, 100, 100, 100};

    private Handler handler;
    private Process reader;
    private final Runnable closeIdleReader = () -> closeIfIdle();

    @Override public boolean onCreate() {
        HandlerThread thread = new HandlerThread("nx809j-probe-idle");
        thread.start();
        handler = new Handler(thread.getLooper());
        return true;
    }

    private synchronized void closeIfIdle() {
        if (SystemClock.elapsedRealtime() - lastRead >= 8000) closeReader();
    }

    private synchronized void closeReader() {
        if (reader != null) {
            try { reader.getOutputStream().close(); } catch (IOException ignored) { }
            reader.destroy();
            reader = null;
        }
    }

    // Keep a fixed-command root reader alive only while clients poll.
    private synchronized int[] readAsRoot() throws Exception {
        if (reader == null || !reader.isAlive()) {
            closeReader();
            String su = new File("/debug_ramdisk/su").canExecute() ? "/debug_ramdisk/su" : "su";
            String command = "while IFS= read -r request; do [ \"$request\" = read ] || exit 1; " +
                "cat " + BASE + "enable " + BASE + "x " + BASE + "y " + BASE + "z || exit 1; echo END; done";
            reader = new ProcessBuilder(su, "-c", command).redirectErrorStream(true).start();
        }
        try {
            OutputStream out = reader.getOutputStream();
            out.write("read\n".getBytes("US-ASCII"));
            out.flush();
            InputStream in = reader.getInputStream();
            StringBuilder response = new StringBuilder();
            long deadline = SystemClock.elapsedRealtime() + 6000;
            while (SystemClock.elapsedRealtime() < deadline && response.length() < 128) {
                if (in.available() > 0) {
                    int c = in.read();
                    if (c < 0) break;
                    response.append((char)c);
                    if (response.toString().endsWith("END\n")) {
                        String values = response.substring(0, response.length() - 4).trim();
                        int[] result = parse(values.split("\\s+"));
                        handler.removeCallbacks(closeIdleReader);
                        handler.postDelayed(closeIdleReader, 10000);
                        return result;
                    }
                } else {
                    if (!reader.isAlive()) break;
                    Thread.sleep(10);
                }
            }
            throw new IOException("root reader timeout");
        } catch (Exception e) {
            closeReader();
            throw e;
        }
    }

    private static String direct(String field) throws IOException {
        try (FileInputStream in = new FileInputStream(new File(BASE + field))) {
            byte[] buf = new byte[16];
            int n = in.read(buf);
            if (n <= 0) throw new IOException("empty");
            return new String(buf, 0, n, "US-ASCII").trim();
        }
    }

    private static int[] parse(String[] values) throws IOException {
        if (values.length != 4) throw new IOException("invalid count");
        int[] result = new int[5];
        result[0] = 1;
        for (int i = 0; i < 4; i++) {
            if (!values[i].matches("[0-9]{1,3}")) throw new IOException("invalid value");
            int value = Integer.parseInt(values[i]);
            if (i == 0 ? value > 1 : value > 200) throw new IOException("out of range");
            result[i + 1] = value;
        }
        return result;
    }

    private synchronized int[] readSnapshot() {
        long now = SystemClock.elapsedRealtime();
        if (now - lastRead < 1500) return snapshot.clone();
        try {
            try {
                snapshot = parse(new String[]{direct("enable"), direct("x"), direct("y"), direct("z")});
            } catch (IOException denied) {
                snapshot = readAsRoot();
            }
        } catch (Exception e) {
            snapshot = new int[]{0, 0, 100, 100, 100};
        }
        lastRead = SystemClock.elapsedRealtime();
        return snapshot.clone();
    }

    @Override public Cursor query(Uri uri, String[] projection, String selection,
                                  String[] selectionArgs, String sortOrder) {
        if (!GYRO.equals(uri) || projection != null || selection != null ||
            selectionArgs != null || sortOrder != null)
            throw new IllegalArgumentException("Only the fixed gyro snapshot is supported");
        int[] values = readSnapshot();
        MatrixCursor cursor = new MatrixCursor(COLUMNS, 1);
        cursor.addRow(new Object[]{values[0], values[1], values[2], values[3], values[4]});
        return cursor;
    }

    @Override public String getType(Uri uri) {
        if (!GYRO.equals(uri)) throw new IllegalArgumentException("Unknown URI");
        return "vnd.android.cursor.item/vnd.dev.nx809j.lab.probe.gyro";
    }

    @Override public Uri insert(Uri uri, ContentValues values) { throw new UnsupportedOperationException(); }
    @Override public int update(Uri uri, ContentValues values, String s, String[] a) { throw new UnsupportedOperationException(); }
    @Override public int delete(Uri uri, String s, String[] a) { throw new UnsupportedOperationException(); }
}
