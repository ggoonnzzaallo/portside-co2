#ifndef PORTSIDE_H
#define PORTSIDE_H
#include "indicator.h"
#include "scd4x_i2c.h"
#include "sensirion_i2c_hal.h"

/* A single serialized sensor worker. USB reset / suspend can interrupt every bus
   operation. The target must cut power immediately and cancel the transaction. */
typedef enum { OFF, DRAIN, STARTING, RUN, RETRY, LATCHED } phase;
typedef enum { OK, BUS, TIMEOUT, RANGE, SETUP } fault;
enum { RETRIES=2, POLL_MS=500, OFF_MS=1000, START_MS=60 };
typedef struct {
    indicator light;
    phase state;
    fault error;
    uint32_t since, last, poll, sequence;
    uint16_t ppm;
    uint8_t retries, good;
    bool fresh;
} portside;
/* Platform owns pin ordering. false must release the bus before disabling PA9. */
void sensor_power(bool on);
static inline void invalidate(portside *p){
    indicator_reset(&p->light);
    p->fresh=false; p->ppm=0; p->good=0;
}
static inline void portside_off(portside *p){
    sensor_power(false);
    *p=(portside){0};
}
/* Keep the retry budget, fault latch and counter across USB state changes. */
static inline void portside_pause(portside *p){
    sensor_power(false);
    invalidate(p);
    if(p->state!=LATCHED)p->state=OFF;
}
static inline void fail(portside *p,uint32_t now,fault why){
    invalidate(p); sensor_power(false);
    p->error=why; p->since=now;
    if(p->retries<RETRIES){ ++p->retries; p->state=RETRY; }
    else p->state=LATCHED;
}
static inline uint8_t status_led(const portside *p,uint32_t now){
    if(p->state==OFF) return LED_OFF;
    if(p->error!=OK){
        uint32_t t=now%2000;
        return (t<125 || (t>=250 && t<375))?LED_RED:LED_OFF;
    }
    if(p->light.shown) return p->light.shown;
    return now%2000<500?LED_YELLOW:LED_OFF;
}
static inline bool begin_sensor(uint16_t meters,uint32_t pa,bool fast){
    if(meters>3000 || (pa && (pa<70000 || pa>120000))) return false;
    scd4x_init(SCD40_I2C_ADDR_62);
    uint16_t asc=1;
    return !scd4x_set_automatic_self_calibration_enabled(0) &&
           !scd4x_get_automatic_self_calibration_enabled(&asc) && !asc &&
           !scd4x_set_sensor_altitude(meters) &&
           !(fast ? scd4x_start_periodic_measurement() :
                    scd4x_start_low_power_periodic_measurement()) &&
           (!pa || !scd4x_set_ambient_pressure(pa));
}
/* now is monotonic ms mod 2^32. Call even if the last data-ready bit was 0.
   Return true exactly once per accepted conversion. */
static inline bool step(portside *p,uint32_t now,bool configured,bool suspended,
                        uint16_t meters,uint32_t pa,bool fast){
    if(!configured || suspended){ portside_pause(p); return false; }
    switch(p->state){
    case OFF:
        sensor_power(false);p->since=now;p->state=DRAIN;break;
    case DRAIN: case RETRY:
        if(now-p->since>=OFF_MS){
            sensor_power(true);p->since=now;p->state=STARTING;
        }
        break;
    case STARTING:
        if(now-p->since>=START_MS){
            if(!begin_sensor(meters,pa,fast)) fail(p,now,SETUP);
            else { p->last=p->poll=now; p->state=RUN; }
        }
        break;
    case RUN: {
        if(now-p->last >= (fast?12000u:STALE_MS)){ fail(p,now,TIMEOUT); break; }
        if(now-p->poll<POLL_MS) break;
        p->poll=now;
        bool ready=false;
        uint16_t ppm=0;
        int32_t temp,rh;
        if(scd4x_get_data_ready_status(&ready)){ fail(p,now,BUS); break; }
        if(!ready) break;
        if(scd4x_read_measurement(&ppm,&temp,&rh)){fail(p,now,BUS);break;}
        if(!ppm || ppm>40000){fail(p,now,RANGE);break;}
        p->sequence++;p->ppm=ppm;p->last=now;p->fresh=true;p->error=OK;
        if(p->good<3 && ++p->good==3) p->retries=0;
        indicator_sample(&p->light,now,true,ppm);
        return true;
    }
    case LATCHED: break;
    }
    return false;
}
#endif
