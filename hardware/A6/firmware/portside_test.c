/* Host tests use the actual Sensirion driver. Only the physical bus is mocked. */
#include "portside.h"
#include <assert.h>
#include <stdio.h>
static uint16_t cmd,expected_alt,expected_hpa;
static unsigned int written,pressure_calls;
static bool ready,crc_fault,write_fail,asc_mismatch;
static uint16_t value;
static uint8_t crc(const uint8_t *p){
    uint8_t c=255;
    for(int i=0;i<2;i++){
        c^=p[i];
        for(int j=0;j<8;j++) c=(uint8_t)((c<<1)^((c&128)?49:0));
    }
    return c;
}
static void word(uint8_t *dst,uint16_t v){
    dst[0]=(uint8_t)(v>>8);dst[1]=(uint8_t)v;dst[2]=crc(dst);
}
void sensirion_i2c_hal_sleep_usec(uint32_t delay){ (void)delay; }
int8_t sensirion_i2c_hal_write(uint8_t addr,const uint8_t *b,uint8_t n){
    ++written;
    assert(addr==0x62 && (n==2 || n==5));
    if(write_fail) return -1;
    cmd=(uint16_t)(b[0]*256u+b[1]);
    if(n==5){
        assert(crc(b+2)==b[4]);
        uint16_t v=(uint16_t)(b[2]*256u+b[3]);
        switch(cmd){
        case 0x2416: assert(!v); break;
        case 0x2427: assert(v==expected_alt); break;
        case 0xe000: assert(v==expected_hpa); ++pressure_calls; break;
        default: assert(0);
        }
    }else assert(cmd==0x2313 || cmd==0x21b1 || cmd==0x21ac || cmd==0xe4b8 || cmd==0xec05);
    return 0;
}
int8_t sensirion_i2c_hal_read(uint8_t addr,uint8_t *b,uint8_t n){
    assert(addr==0x62);
    switch(cmd){
    case 0x2313: assert(n==3); word(b,asc_mismatch?1:0);break;
    case 0xe4b8: assert(n==3); word(b,ready?0x8001:0x8000);break;
    case 0xec05:
        assert(n==9 && ready); ready=false;
        word(b,value);word(b+3,25000);word(b+6,35000);
        if(crc_fault)b[8]^=1;
        break;
    default: assert(0);
    }
    return 0;
}
static bool rail;
static unsigned starts;
void sensor_power(bool on){ if(on){assert(!rail);starts++;} rail=on; }
int main(void){
    portside s={0};
    assert(crc((uint8_t[]){0xbe,0xef})==0x92);
    assert(!begin_sensor(3001,0,false) && !begin_sensor(0,69000,false) && !written);
    expected_alt=150;expected_hpa=995;
    uint32_t t=UINT32_MAX-10000;bool fast=false;
    #define run(ms) step(&s,t+=(ms),true,false,150,99500,fast)
    #define boot() do{run(999);assert(!rail);run(1);assert(rail);run(START_MS-1);assert(s.state==STARTING);run(1);}while(0)
    #define sample(x) do{ready=true;value=(x);assert(run(30000));}while(0)
    step(&s,t,false,false,0,0,false);assert(!rail && !written);
    run(0);boot();assert(pressure_calls==1 && s.state==RUN && !s.fresh);
    run(64999);assert(s.state==RUN);run(1);
    assert(s.error==TIMEOUT && s.state==RETRY && !rail && !s.fresh);
    boot();run(65000);boot();run(65000);run(180000);
    assert(!rail && starts==3 && s.state==LATCHED);
    assert(status_led(&s,0)==LED_RED && !status_led(&s,200) && status_led(&s,250)==LED_RED);
    step(&s,t,true,true,0,0,false);
    run(5000);assert(!rail && s.retries==2 && s.state==LATCHED && starts==3);
    portside_off(&s); run(1);boot();sample(700);sample(700);
    assert(s.light.shown==LED_GREEN && s.sequence==2);
    run(65000);assert(s.state==RETRY && !s.fresh && !s.light.shown && !rail);
    boot(); sample(2100);sample(2050);sample(2050);
    assert(s.light.shown==LED_RED && s.retries==0);
    crc_fault=ready=true;run(30000);assert(!s.fresh && !rail && s.error==BUS);
    crc_fault=false;boot();sample(399);assert(!s.light.shown && s.fresh);
    sample(701);sample(702);assert(s.retries==0 && s.light.shown==LED_GREEN);
    step(&s,t,true,true,0,0,false);
    assert(!rail && !s.fresh && !status_led(&s,t) && s.state==OFF);
    run(1);boot();write_fail=true;run(501);assert(!rail && s.error==BUS);
    write_fail=false;asc_mismatch=true;boot();assert(s.error==SETUP && !rail);
    asc_mismatch=false;boot();ready=true;value=65535;run(500);
    assert(s.error==RANGE && s.state==LATCHED && !rail);
    portside_off(&s);fast=true;run(1);boot();run(12000);
    assert(s.error==TIMEOUT && s.state==RETRY);
    boot();step(&s,t,false,false,0,0,true);assert(!rail && s.state==OFF);
    puts("USB gating, wrap, first and later deadlines, retry cap, CRC, NACK, pressure, ASC, 5s and 30s passed.");
}
