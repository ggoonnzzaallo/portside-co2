#ifndef PORTSIDE_H
#define PORTSIDE_H
#include "indicator.h"
#include "scd4x_i2c.h"
#include "sensirion_i2c_hal.h"

/* One sensor, one serialized caller. Use a monotonic clock in ms. Never block
 * the USB event loop on I2C. The caller owns PA9, bus pins and suspend power. */
typedef struct {
    indicator light;
    uint16_t ppm;
    uint32_t timestamp;
    bool running, fresh, in_spec;
} portside;

static inline void portside_expire(portside *p) {
    indicator_reset(&p->light);
    p->fresh=false;
    p->in_spec=false;
    p->ppm=0;
}
static inline void portside_suspend(portside *p) {
    portside_expire(p);
    p->running=false;
}
/* Call only after a fresh rail power-on with approved USB power and a ready
 * I2C bus. Altitude in meters above sea level. Optional station pressure in Pa
 * supersedes altitude. Use 0 pressure to omit it. No EEPROM/forced calibration. */
static inline bool portside_begin(portside *p,uint16_t meters,uint32_t pa) {
    portside_suspend(p);
    if(meters>3000 || (pa && (pa<70000 || pa>120000))) return false;
    sensirion_i2c_hal_sleep_usec(35000);
    scd4x_init(SCD40_I2C_ADDR_62);
    uint16_t asc=1;
    if(scd4x_set_automatic_self_calibration_enabled(0) ||
       scd4x_get_automatic_self_calibration_enabled(&asc) || asc ||
       scd4x_set_sensor_altitude(meters) ||
       scd4x_start_low_power_periodic_measurement() ||
       (pa && scd4x_set_ambient_pressure(pa))) return false;
    p->running=true;
    return true;
}
static inline uint8_t portside_tick(portside *p,uint32_t now) {
    if(p->fresh && (uint32_t)(now-p->timestamp)>=STALE_MS) portside_expire(p);
    return indicator_tick(&p->light,now);
}
enum poll_result { PORTSIDE_ERROR=-1, PORTSIDE_WAIT=0, PORTSIDE_NEW=1 };
static inline enum poll_result portside_poll(portside *p,uint32_t now) {
    bool ready=false;
    uint16_t ppm;
    int32_t temp,rh;
    portside_tick(p,now);
    if(!p->running || scd4x_get_data_ready_status(&ready)) goto bad;
    if(!ready) return PORTSIDE_WAIT;
    if(scd4x_read_measurement(&ppm,&temp,&rh) || !ppm) goto bad;
    p->ppm=ppm;
    p->timestamp=now;
    p->fresh=true;
    p->in_spec=ppm>=400 && ppm<=2000;
    indicator_sample(&p->light,now,true,ppm);
    return PORTSIDE_NEW;
bad:
    portside_expire(p);
    return PORTSIDE_ERROR;
}
#endif
