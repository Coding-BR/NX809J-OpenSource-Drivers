#include <android/sensor.h>
#include <android/looper.h>
#include <time.h>
#include <stdio.h>
#include <stdlib.h>

static double seconds(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}
int main(void) {
    ASensorManager *m = ASensorManager_getInstanceForPackage("com.android.shell");
    ALooper *l = ALooper_prepare(ALOOPER_PREPARE_ALLOW_NON_CALLBACKS);
    if (!m || !l) return 1;
    ASensorEventQueue *q = ASensorManager_createEventQueue(m,l,1,NULL,NULL);
    if (!q) return 2;
    const ASensor *a = ASensorManager_getDefaultSensor(m, ASENSOR_TYPE_ACCELEROMETER);
    const ASensor *g = ASensorManager_getDefaultSensor(m, ASENSOR_TYPE_GYROSCOPE);
    if (!a || !g) return 3;
    if (ASensorEventQueue_enableSensor(q,a)<0 || ASensorEventQueue_enableSensor(q,g)<0) return 4;
    ASensorEventQueue_setEventRate(q,a,20000);
    ASensorEventQueue_setEventRate(q,g,20000);
    double until=seconds()+8;
    ASensorEvent events[64];
    while (seconds()<until) {
        ALooper_pollOnce(100,NULL,NULL,NULL);
        ssize_t n;
        while ((n=ASensorEventQueue_getEvents(q,events,64))>0)
            for (ssize_t i=0;i<n;i++)
                if (events[i].type==1 || events[i].type==4)
                    printf("%d,%lld,%.6f,%.6f,%.6f\n",events[i].type,
                           (long long)events[i].timestamp,events[i].data[0],
                           events[i].data[1],events[i].data[2]);
    }
    ASensorEventQueue_disableSensor(q,a);
    ASensorEventQueue_disableSensor(q,g);
    ASensorManager_destroyEventQueue(m,q);
    return 0;
}
