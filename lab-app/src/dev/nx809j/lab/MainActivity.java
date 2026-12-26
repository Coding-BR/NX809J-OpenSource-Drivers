package dev.nx809j.lab;

import android.app.Activity;
import android.net.LocalServerSocket;
import android.net.LocalSocket;
import android.os.Bundle;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import org.json.JSONObject;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.concurrent.TimeUnit;

public final class MainActivity extends Activity {
    private TextView status;
    private Button start, stop;
    private volatile LocalServerSocket server;
    private volatile boolean active;
    private byte[] token;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        int p = (int)(24 * getResources().getDisplayMetrics().density);
        layout.setPadding(p, p, p, p);
        status = new TextView(this);
        status.setTextSize(18);
        status.setText("NX809J Lab\nPonte local desligada. Ao iniciar, o Magisk poderá solicitar acesso root.");
        layout.addView(status);
        start = new Button(this);
        start.setText("Iniciar ponte local");
        layout.addView(start);
        stop = new Button(this);
        stop.setText("Parar ponte");
        stop.setEnabled(false);
        layout.addView(stop);
        start.setOnClickListener(v -> startBridge());
        stop.setOnClickListener(v -> stopBridge());
        setContentView(layout);
    }

    private synchronized void startBridge() {
        if (active) return;
        start.setEnabled(false);
        status.setText("Verificando acesso root…");
        new Thread(() -> {
            try {
                String identity = root("id -u");
                if (!identity.equals("0")) throw new IOException("root indisponível");
                byte[] random = new byte[32];
                new SecureRandom().nextBytes(random);
                StringBuilder hex = new StringBuilder();
                for (byte b : random) hex.append(String.format(java.util.Locale.US, "%02x", b & 255));
                File f = new File(getFilesDir(), "control.token");
                try (FileOutputStream out = new FileOutputStream(f)) {
                    out.write(hex.toString().getBytes(StandardCharsets.US_ASCII));
                }
                token = hex.toString().getBytes(StandardCharsets.US_ASCII);
                synchronized (this) {
                    if (isFinishing() || isDestroyed()) { f.delete(); return; }
                    server = new LocalServerSocket("nx809j_lab");
                    active = true;
                }
                runOnUiThread(() -> {
                    status.setText("Ponte ativa. Use lab-app/client.py pelo USB.\nLeituras nos dois conjuntos. Testes com restauração somente na variante isolada.");
                    stop.setEnabled(true);
                });
                serve();
            } catch (Exception e) {
                stopBridge();
                runOnUiThread(() -> {
                    status.setText("Falha ao iniciar: " + e.getMessage());
                    start.setEnabled(true);
                });
            }
        }, "bridge").start();
    }

    private void serve() throws IOException {
        while (active) {
            LocalServerSocket s = server;
            if (s == null) break;
            try (LocalSocket client = s.accept()) {
                client.setSoTimeout(5000);
                String line = readLine(client.getInputStream());
                JSONObject response;
                try { response = handle(line); }
                catch (Exception e) { response = error(e.getMessage()); }
                client.getOutputStream().write((response.toString() + "\n").getBytes(StandardCharsets.UTF_8));
            } catch (IOException e) {
                if (!active) break;
            }
        }
    }

    private static String readLine(InputStream in) throws IOException {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        for (int i = 0; i < 256; i++) {
            int c = in.read();
            if (c == '\n') return bytes.toString("US-ASCII");
            if (c < 32 || c > 126) throw new IOException("invalid request");
            bytes.write(c);
        }
        throw new IOException("request too long");
    }

    private JSONObject handle(String line) throws Exception {
        String[] a = line.split(" ", -1);
        if (a.length < 2 || !MessageDigest.isEqual(token, a[0].getBytes(StandardCharsets.US_ASCII)))
            return error("unauthorized");
        if (a.length == 2 && a[1].equals("status")) {
            JSONObject o = new JSONObject();
            o.put("ok", true); o.put("root_uid", root("id -u")); o.put("version", 1);
            return o;
        }
        if (a.length == 4 && a[1].equals("sample")) {
            if (!(a[2].equals("both") || a[2].equals("accel") || a[2].equals("gyro")) ||
                !a[3].matches("[0-9]{1,2}")) return error("invalid sample request");
            int seconds = Integer.parseInt(a[3]);
            if (seconds < 1 || seconds > 10) return error("seconds out of range");
            return SensorSampler.sample(this, a[2], seconds);
        }
        boolean read = a.length == 5 && a[1].equals("read");
        boolean test = a.length == 6 && a[1].equals("test") && a[2].equals("probe");
        if (!read && !test) return error("invalid command");
        String path = path(a[2], a[3], a[4]);
        if (read) {
            String value = root("cat " + path);
            if (!value.matches("[0-9]{1,3}")) return error("invalid value");
            return new JSONObject().put("ok", true).put("path", path).put("value", Integer.parseInt(value));
        }
        if (!a[5].matches("[0-9]{1,3}")) return error("invalid number");
        int value = Integer.parseInt(a[5]);
        if (value > (a[4].equals("enable") ? 1 : 200)) return error("out of range");
        // Only the isolated probe can be written. Restore even when a write fails.
        String script = "p=" + path + "; old=$(cat \"$p\") || exit 1; " +
            "case \"$old\" in ''|*[!0-9]*) exit 1;; esac; " +
            "trap 'printf \"%s\\n\" \"$old\" > \"$p\"' EXIT; " +
            "printf '%s\\n' " + value + " > \"$p\" || exit 1; " +
            "got=$(cat \"$p\") || exit 1; " +
            "printf '%s\\n' \"$old\" > \"$p\" || exit 1; " +
            "restored=$(cat \"$p\") || exit 1; trap - EXIT; " +
            "printf '%s %s %s' \"$old\" \"$got\" \"$restored\"";
        String result = root(script);
        String[] values = result.split(" ");
        if (values.length != 3 || !values[0].equals(values[2]) || !values[1].equals("" + value))
            return error("test or restoration mismatch: " + result);
        return new JSONObject().put("ok", true).put("before", values[0])
            .put("test", values[1]).put("restored", values[2]);
    }

    private static String path(String group, String sensor, String field) throws IOException {
        if (!(group.equals("original") || group.equals("probe")) ||
            !(sensor.equals("gyro") || sensor.equals("accel")) ||
            !(field.equals("enable") || field.equals("x") || field.equals("y") || field.equals("z")))
            throw new IOException("invalid target");
        String base = group.equals("original") ? "/sys/class/sensors_sensitivity/" + sensor
            : "/sys/class/nx809j_sensor_probe/nx809j_probe_" + sensor;
        return base + "/" + sensor + "_" + field;
    }

    private static String root(String command) throws Exception {
        // Some NX809J builds restrict traversal of /system/xbin to the shell group.
        String su = new File("/debug_ramdisk/su").canExecute() ? "/debug_ramdisk/su" : "su";
        Process p = new ProcessBuilder(su, "-c", command).redirectErrorStream(true).start();
        if (!p.waitFor(15, TimeUnit.SECONDS)) {
            p.destroyForcibly();
            throw new IOException("root timeout");
        }
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        try (InputStream in = p.getInputStream()) {
            byte[] buf = new byte[512];
            int n;
            while ((n = in.read(buf)) != -1 && out.size() < 4096) out.write(buf, 0, n);
        }
        String result = out.toString("UTF-8").trim();
        if (p.exitValue() != 0) throw new IOException("root command failed: " + result);
        return result;
    }

    private static JSONObject error(String message) {
        JSONObject o = new JSONObject();
        try { o.put("ok", false); o.put("error", message == null ? "error" : message); }
        catch (Exception ignored) { }
        return o;
    }

    private synchronized void stopBridge() {
        active = false;
        if (server != null) {
            try { server.close(); } catch (IOException ignored) { }
            server = null;
        }
        new File(getFilesDir(), "control.token").delete();
        runOnUiThread(() -> {
            status.setText("Ponte local desligada.");
            start.setEnabled(true);
            stop.setEnabled(false);
        });
    }

    @Override protected void onDestroy() { stopBridge(); super.onDestroy(); }
}
