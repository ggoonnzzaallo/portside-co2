#include "indicator.h"
#include <assert.h>
#include <stdio.h>

int main(void) {
    indicator s={0};
    uint32_t t=0;
    #define read_ppm(p, colour) assert(indicator_sample(&s,t+=30000u,true,(p))==(colour))
    assert(indicator_tick(&s,t)==LED_OFF);
    read_ppm(400,LED_OFF);
    assert(indicator_sample(&s,t,true,400)==LED_OFF);
    read_ppm(799,LED_GREEN);
    read_ppm(3200,LED_GREEN);
    read_ppm(500,LED_GREEN);
    read_ppm(800,LED_YELLOW);
    read_ppm(800,LED_YELLOW);
    read_ppm(1499,LED_YELLOW);
    read_ppm(1500,LED_YELLOW);
    read_ppm(1500,LED_RED);
    read_ppm(1450,LED_RED);
    read_ppm(1449,LED_RED);
    read_ppm(1449,LED_YELLOW);
    read_ppm(750,LED_YELLOW);
    read_ppm(749,LED_YELLOW);
    read_ppm(749,LED_GREEN);
    read_ppm(1500,LED_GREEN);
    read_ppm(2500,LED_RED);
    read_ppm(399,LED_OFF);
    read_ppm(1500,LED_OFF);
    read_ppm(1600,LED_RED);
    assert(indicator_tick(&s,t+64999)==LED_RED);
    assert(indicator_tick(&s,t+65000)==LED_OFF);
    read_ppm(900,LED_OFF);
    read_ppm(1000,LED_YELLOW);
    assert(indicator_sample(&s,t+1,false,1000)==LED_OFF);
    t=UINT32_MAX-40000;
    read_ppm(650,LED_OFF);
    read_ppm(600,LED_GREEN);
    t+=70000;
    read_ppm(650,LED_OFF);
    read_ppm(610,LED_GREEN);
    assert(indicator_reset(&s)==LED_OFF);
    read_ppm(799,LED_OFF);
    read_ppm(801,LED_YELLOW);
    for(int i=0;i<9;i++){read_ppm(799,LED_YELLOW);read_ppm(801,LED_YELLOW);}
    read_ppm(1500,LED_YELLOW);
    read_ppm(1510,LED_RED);
    read_ppm(690,LED_RED);
    read_ppm(700,LED_GREEN);
    read_ppm(1600,LED_GREEN);
    read_ppm(799,LED_GREEN);
    for(int i=0;i<10;i++){read_ppm(1600,LED_YELLOW);read_ppm(799,LED_YELLOW);}
    read_ppm(701,LED_YELLOW);
    read_ppm(702,LED_GREEN);
    for (int p=0;p<=65535;++p) {
        indicator_reset(&s);
        read_ppm(p,LED_OFF);
        read_ppm(p,p<400||p>40000?LED_OFF:p<800?LED_GREEN:p<1500?LED_YELLOW:LED_RED);
    }
    puts("Indicator transitions, timeout, wrap and all 65536 input values passed.");
}
