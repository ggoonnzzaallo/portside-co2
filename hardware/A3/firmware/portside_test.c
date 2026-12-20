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
    }else assert(cmd==0x2313 || cmd==0x21ac || cmd==0xe4b8 || cmd==0xec05);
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
int main(void){
    portside p={0};
    assert(crc((uint8_t[]){0xbe,0xef})==0x92);
    assert(!portside_begin(&p,3001,0) && !portside_begin(&p,0,69000) && !written);
    expected_alt=150;expected_hpa=995;
    assert(portside_begin(&p,150,99500) && pressure_calls==1);
    assert(portside_poll(&p,1000)==PORTSIDE_WAIT && !p.fresh);
    value=725;ready=true;
    assert(portside_poll(&p,30000)==PORTSIDE_NEW && p.ppm==725 && p.in_spec);
    assert(portside_poll(&p,31000)==PORTSIDE_WAIT && !p.light.shown);
    ready=true;
    assert(portside_poll(&p,60000)==PORTSIDE_NEW && p.light.shown==LED_GREEN);
    crc_fault=true;ready=true;
    assert(portside_poll(&p,90000)==PORTSIDE_ERROR && !p.fresh && !p.light.shown);
    crc_fault=false;ready=true;value=2050;
    assert(portside_poll(&p,120000)==PORTSIDE_NEW && !p.in_spec && p.fresh);
    ready=true;
    assert(portside_poll(&p,150000)==PORTSIDE_NEW && p.light.shown==LED_RED);
    assert(!portside_tick(&p,215000) && !p.fresh);
    portside_suspend(&p);
    assert(portside_poll(&p,216000)==PORTSIDE_ERROR && !p.fresh);
    assert(portside_begin(&p,150,0) && pressure_calls==1);
    write_fail=true;
    assert(portside_poll(&p,220000)==PORTSIDE_ERROR && !p.fresh);
    write_fail=false;asc_mismatch=true;
    assert(!portside_begin(&p,150,0) && !p.running);
    puts("Power-up, portable ASC, pressure, data ready, CRC, range, age and suspend passed.");
}
