/* Trace every yield to the USB worker while exercising production bus code. */
#include <stdint.h>
#include <stdbool.h>
#include <assert.h>
#include <stdio.h>
#define EN (1u<<9)
#define SCL (1u<<10)
#define SDA (1u<<11)
#define BUS_PINS (SCL|SDA)
static struct {uint32_t CFGHR,INDR,BSHR,BCR;} pins;
#define GPIOA (&pins)
static unsigned configuration=1;
static bool asleep,cancelled,powered,hold,ack;
static unsigned counts,cycles,stop_at,raised;
static uint32_t ticks(void){ return counts+=24; }
static void service(void);
#include "bus.h"
static void service(void){
    cycles++;
    unsigned modes=(pins.CFGHR>>8)&255;
    assert((modes&15)==2 || (modes&15)==4);
    assert((modes>>4)==2 || (modes>>4)==4);
    assert(!(pins.BSHR&BUS_PINS));
    assert((pins.CFGHR&0xffff00ff)==0xabcd0020);
    if(modes==0x44)raised++;
    if(cycles==stop_at){cancelled=true;sensor_power(false);}
    pins.INDR=((!hold && (modes&15)==4)?SCL:0) |
              ((!ack && (modes>>4)==4)?SDA:0);
}
static void start(void){
    cycles=raised=0;stop_at=0;cancelled=hold=ack=false;
    pins.CFGHR=0xabcd4420; pins.INDR=BUS_PINS; sensor_power(true);
    assert(pins.BCR==BUS_PINS && pins.BSHR==EN);
}
int main(void){
    start(); ack=true;assert(put(0xff) && raised);
    ack=false;assert(!put(0xff));
    start();hold=true;pins.INDR=0;assert(!high());
    start();assert(!begin_bus(0x62,false)); /* bus released, no sensor ACK */
    unsigned n=cycles;
    for(unsigned i=1;i<=n;i++){
        start();stop_at=i;
        assert(!begin_bus(0x62,false));assert(cancelled && !powered);
        assert((pins.CFGHR&0xff00)==0x4400 && pins.BCR==EN);
        assert(end_bus(false)==-1 && (pins.CFGHR&0xff00)==0x4400);
    }
    printf("X0 low/high-Z, ACK/NACK, held SCL and %u cancellation positions passed.\n",n);
}
