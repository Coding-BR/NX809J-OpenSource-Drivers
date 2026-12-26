package dev.nx809j.lab;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.net.LocalServerSocket;
import android.net.LocalSocket;
import android.os.IBinder;
import android.system.Os;
import android.system.OsConstants;
import android.util.Log;
import org.json.JSONObject;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.Locale;
import java.util.concurrent.TimeUnit;

/** Headless, read-only diagnostics over an authenticated local socket. */
public final class LabService extends Service {
    private volatile LocalServerSocket server;
    private volatile boolean active;
    private byte[] token;

    @Override public void onCreate() {
        super.onCreate();
        BootDiagnostics.record(this, "service", "created");
        NotificationManager notifications = getSystemService(NotificationManager.class);
        String channel = "nx809j_diagnostics";
        notifications.createNotificationChannel(new NotificationChannel(
            channel, "NX809J Lab", NotificationManager.IMPORTANCE_LOW));
        Notification notification = new Notification.Builder(this, channel)
            .setSmallIcon(android.R.drawable.stat_notify_sync)
            .setContentTitle("NX809J Lab")
            .setContentText("Serviço local ativo")
            .setOngoing(true).build();
        startForeground(809, notification);
        BootDiagnostics.record(this, "service", "foreground");
        try {
            byte[] random = new byte[32];
            new SecureRandom().nextBytes(random);
            StringBuilder hex = new StringBuilder();
            for (byte b : random) hex.append(String.format(Locale.US, "%02x", b & 255));
            token = hex.toString().getBytes(StandardCharsets.US_ASCII);
            server = new LocalServerSocket("nx809j_lab");
            File temp = new File(getFilesDir(), "control.token.tmp");
            try (FileOutputStream out = new FileOutputStream(temp)) { out.write(token); }
            if (!temp.renameTo(new File(getFilesDir(), "control.token")))
                throw new IOException("Cannot save local token");
            active = true;
            new Thread(this::serve, "nx809j-lab").start();
            BootDiagnostics.record(this, "service", "socket_ready");
        } catch (IOException e) {
            BootDiagnostics.record(this, "service", "socket_error");
            Log.e("NX809JLab", "Unable to open local diagnostics", e);
            closeSocket();
            stopSelf();
        }
    }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        return START_STICKY;
    }

    @Override public IBinder onBind(Intent intent) { return null; }

    private void serve() {
        while (active) {
            LocalServerSocket socket = server;
            if (socket == null) break;
            try (LocalSocket client = socket.accept()) {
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
            boolean rootAvailable = false, informationAvailable = false;
            try {
                String[] result = root("id -u || exit 1; cat /sys/class/sensors_sensitivity/gyro/gyro_x 2>/dev/null || echo unavailable").split("[^0-9]+");
                rootAvailable = result.length > 0 && result[0].equals("0");
                informationAvailable = rootAvailable && result.length == 2 && result[1].matches("[0-9]{1,3}");
            } catch (Exception ignored) { }
            return new JSONObject().put("ok", true).put("version", 2)
                .put("root_available", rootAvailable)
                .put("root_uid", rootAvailable ? "0" : JSONObject.NULL)
                .put("information_available", informationAvailable);
        }
        if (a.length == 4 && a[1].equals("sample")) {
            if (!(a[2].equals("both") || a[2].equals("accel") || a[2].equals("gyro")) ||
                !a[3].matches("[0-9]{1,2}")) return error("invalid sample request");
            int seconds = Integer.parseInt(a[3]);
            if (seconds < 1 || seconds > 10) return error("seconds out of range");
            return SensorSampler.sample(this, a[2], seconds);
        }
        if (a.length == 5 && a[1].equals("read")) {
            String path = path(a[2], a[3], a[4]);
            String value = root("cat " + path);
            if (!value.matches("[0-9]{1,3}")) return error("invalid value");
            return new JSONObject().put("ok", true).put("path", path).put("value", Integer.parseInt(value));
        }
        return error("invalid command");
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
        String su = new File("/debug_ramdisk/su").canExecute() ? "/debug_ramdisk/su" : "su";
        Process p = new ProcessBuilder(su, "-c", command).redirectErrorStream(true).start();
        if (!p.waitFor(8, TimeUnit.SECONDS)) {
            p.destroyForcibly();
            throw new IOException("root timeout");
        }
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        try (InputStream in = p.getInputStream()) {
            byte[] buf = new byte[512];
            int n;
            while ((n = in.read(buf)) != -1 && out.size() < 4096) out.write(buf, 0, n);
        }
        if (p.exitValue() != 0) throw new IOException("root command failed");
        return out.toString("UTF-8").trim();
    }

    private static JSONObject error(String message) {
        JSONObject o = new JSONObject();
        try { o.put("ok", false); o.put("error", message == null ? "error" : message); }
        catch (Exception ignored) { }
        return o;
    }

    private void closeSocket() {
        active = false;
        if (server != null) {
            // Wake a pending accept before closing the listening socket.
            try { Os.shutdown(server.getFileDescriptor(), OsConstants.SHUT_RDWR); }
            catch (Exception ignored) { }
            try { server.close(); } catch (IOException ignored) { }
            server = null;
        }
        new File(getFilesDir(), "control.token").delete();
        new File(getFilesDir(), "control.token.tmp").delete();
    }

    @Override public void onDestroy() {
        closeSocket();
        stopForeground(STOP_FOREGROUND_REMOVE);
        super.onDestroy();
    }
}
