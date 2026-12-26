package dev.nx809j.lab;

import android.content.Context;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.os.Handler;
import android.os.HandlerThread;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

/** Bounded foreground sampling through Android's sensor framework. */
final class SensorSampler implements SensorEventListener {
    private final Map<Integer, Stats> stats = new LinkedHashMap<>();

    private static final class Stats {
        final Sensor sensor;
        final double[] mean = new double[3], m2 = new double[3];
        final double[] min = {Double.POSITIVE_INFINITY, Double.POSITIVE_INFINITY, Double.POSITIVE_INFINITY};
        final double[] max = {Double.NEGATIVE_INFINITY, Double.NEGATIVE_INFINITY, Double.NEGATIVE_INFINITY};
        final double[] last = new double[3];
        long count, firstTime, lastTime;
        int accuracy;
        Stats(Sensor sensor) { this.sensor = sensor; }
        void add(SensorEvent e) {
            if (e.values.length < 3) return;
            for (int i = 0; i < 3; i++) if (!Double.isFinite(e.values[i])) return;
            if (count == 0) firstTime = e.timestamp;
            lastTime = e.timestamp;
            accuracy = e.accuracy;
            count++;
            for (int i = 0; i < 3; i++) {
                double v = e.values[i];
                last[i] = v;
                min[i] = Math.min(min[i], v);
                max[i] = Math.max(max[i], v);
                double delta = v - mean[i];
                mean[i] += delta / count;
                m2[i] += delta * (v - mean[i]);
            }
        }
        JSONObject json() throws Exception {
            JSONObject o = new JSONObject();
            o.put("name", sensor.getName());
            o.put("vendor", sensor.getVendor());
            o.put("type", sensor.getType());
            o.put("unit", sensor.getType() == Sensor.TYPE_ACCELEROMETER ? "m/s^2" : "rad/s");
            o.put("count", count);
            o.put("accuracy", accuracy);
            o.put("rate_hz", count > 1 && lastTime > firstTime
                ? (count - 1) * 1e9 / (lastTime - firstTime) : 0);
            if (count > 0) {
                double[] std = new double[3];
                for (int i = 0; i < 3; i++) std[i] = Math.sqrt(Math.max(0, m2[i] / count));
                o.put("mean", array(mean)); o.put("stddev", array(std));
                o.put("min", array(min)); o.put("max", array(max)); o.put("last", array(last));
            }
            return o;
        }
        private JSONArray array(double[] values) throws org.json.JSONException {
            JSONArray a = new JSONArray();
            for (double value : values) a.put(value);
            return a;
        }
    }

    @Override public synchronized void onSensorChanged(SensorEvent event) {
        Stats s = stats.get(event.sensor.getType());
        if (s != null) s.add(event);
    }
    @Override public void onAccuracyChanged(Sensor sensor, int accuracy) { }

    static JSONObject sample(Context context, String selection, int seconds) throws Exception {
        SensorManager manager = (SensorManager) context.getSystemService(Context.SENSOR_SERVICE);
        if (manager == null) throw new IOException("sensor service unavailable");
        SensorSampler listener = new SensorSampler();
        if (selection.equals("both") || selection.equals("accel")) listener.add(manager, Sensor.TYPE_ACCELEROMETER);
        if (selection.equals("both") || selection.equals("gyro")) listener.add(manager, Sensor.TYPE_GYROSCOPE);
        HandlerThread thread = new HandlerThread("nx809j-sensors");
        thread.start();
        try {
            Handler handler = new Handler(thread.getLooper());
            for (Stats s : listener.stats.values()) {
                if (!manager.registerListener(listener, s.sensor, 20000, 0, handler))
                    throw new IOException("sensor registration failed: " + s.sensor.getName());
            }
            Thread.sleep(seconds * 1000L);
        } finally {
            manager.unregisterListener(listener);
            thread.quitSafely();
            thread.join(2000);
        }
        JSONObject sensors = new JSONObject();
        synchronized (listener) {
            for (Map.Entry<Integer, Stats> entry : listener.stats.entrySet()) {
                String name = entry.getKey() == Sensor.TYPE_ACCELEROMETER ? "accel" : "gyro";
                sensors.put(name, entry.getValue().json());
            }
        }
        return new JSONObject().put("ok", true).put("seconds", seconds).put("sensors", sensors);
    }

    private void add(SensorManager manager, int type) throws IOException {
        Sensor sensor = manager.getDefaultSensor(type);
        if (sensor == null) throw new IOException("sensor unavailable: " + type);
        stats.put(type, new Stats(sensor));
    }
}
