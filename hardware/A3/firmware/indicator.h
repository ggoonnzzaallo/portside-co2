#ifndef PORTSIDE_A2_INDICATOR_H
#define PORTSIDE_A2_INDICATOR_H
#include <stdint.h>
#include <stdbool.h>

/* Output is a GPIOA mask, active high. Only drive the three bits in LED_MASK.
   Call indicator_sample once for each new SCD40 conversion. Tick the timeout
   even when no conversion arrives. Zero-initialize one state per device. */
enum {
    LED_OFF=0, LED_GREEN=1u<<3, LED_YELLOW=1u<<4, LED_RED=1u<<5,
    LED_MASK=LED_GREEN|LED_YELLOW|LED_RED,
    YELLOW_AT=800, RED_AT=1500, RECOVERY_MARGIN=50, STALE_MS=65000
};
typedef struct {
    uint32_t last_ms;
    uint16_t last_ppm;
    uint8_t shown;
} indicator;

static inline uint8_t indicator_reset(indicator *s) {
    *s=(indicator){0};
    return LED_OFF;
}

static inline uint8_t indicator_tick(indicator *s, uint32_t now_ms) {
    if (s->last_ppm && (uint32_t)(now_ms-s->last_ms) >= STALE_MS)
        return indicator_reset(s);
    return s->shown;
}

static inline uint8_t indicator_sample(indicator *s, uint32_t now_ms,
                                       bool valid, uint16_t ppm) {
    if (!valid || ppm<400) return indicator_reset(s);
    indicator_tick(s,now_ms);
    if (s->last_ppm && now_ms==s->last_ms) return s->shown;
    if (s->last_ppm) {
        /* Each threshold needs two crossings. A lone breath spike is ignored.
           800 and 1500 on the way up, 750 and 1450 on the way down. */
        const uint16_t low=ppm<s->last_ppm?ppm:s->last_ppm;
        const uint16_t high=ppm>s->last_ppm?ppm:s->last_ppm;
        if (low>=RED_AT) s->shown=LED_RED;
        else if (s->shown==LED_RED && high>=RED_AT-RECOVERY_MARGIN)
            s->shown=LED_RED;
        else if (high<YELLOW_AT-RECOVERY_MARGIN) s->shown=LED_GREEN;
        else if (low>=YELLOW_AT || s->shown==LED_RED) s->shown=LED_YELLOW;
        else if (s->shown==LED_OFF && high<YELLOW_AT) s->shown=LED_GREEN;
    }
    s->last_ppm=ppm;
    s->last_ms=now_ms;
    return s->shown;
}
#endif
