/* CH32X033F8P6. WCH register definitions from openwch/ch32x035. */
#include "ch32x035.h"
#include "ch32x035_usb.h"
#include "../portside.h"
#include "usb.h"
#ifndef FAST
#define FAST 0
#endif
#ifndef METERS
#define METERS 0
#endif
#ifndef PRESSURE_PA
#define PRESSURE_PA 0
#endif
_Static_assert(METERS>=0 && METERS<=3000,"altitude out of range");
_Static_assert(PRESSURE_PA==0 || (PRESSURE_PA>=70000 && PRESSURE_PA<=120000),"pressure");
#define EN (1u<<9)
#define SCL (1u<<10)
#define SDA (1u<<11)
#define BUS_PINS (SCL|SDA)
static bool powered;
static uint32_t ticks(void){return *(volatile uint32_t *)&SysTick->CNT;}
void *memset(void *p,int c,size_t n){uint8_t *a=p;while(n--)*a++=c;return p;}
void *memcpy(void *p,const void *q,size_t n){
    uint8_t *a=p;const uint8_t *b=q;while(n--)*a++=*b++;return p;
}
void sensor_power(bool on){
    GPIOA->CFGHR=(GPIOA->CFGHR&~0xff00u)|0x4400; /* floating inputs first */
    GPIOA->BSHR=BUS_PINS;
    if(on && configuration==1 && !asleep && !cancelled){
        GPIOA->BSHR=EN; powered=true;
    }else{
        GPIOA->BCR=EN;powered=false;
    }
}
void sensirion_i2c_hal_sleep_usec(uint32_t us){
    while(us && powered){
        uint32_t chunk=us>1000?1000:us;
        uint32_t start=ticks();
        while(powered && ticks()-start<48*chunk) service();
        us-=chunk;
    }
}
static void half(void){sensirion_i2c_hal_sleep_usec(6);}
static bool high(void){
    uint32_t start=ticks();
    GPIOA->BSHR=SCL;
    while(powered && !(GPIOA->INDR&SCL)){
        service();
        if(ticks()-start>=48000)return false;
    }
    half();return powered;
}
static bool pulse(bool one,bool *bit){
    if(one)GPIOA->BSHR=SDA;else GPIOA->BCR=SDA;
    half();if(!high())return false;
    *bit=(GPIOA->INDR&SDA)!=0;
    GPIOA->BCR=SCL;
    return powered;
}
static bool put(uint8_t byte){
    bool bit;
    for(unsigned mask=128;mask;mask>>=1)
        if(!pulse(byte&mask,&bit))return false;
    return pulse(true,&bit) && !bit;
}
static bool begin_bus(uint8_t addr,bool read){
    if(!powered)return false;
    GPIOA->BSHR=BUS_PINS;
    GPIOA->CFGHR=(GPIOA->CFGHR&~0xff00u)|0x6600; /* 2 MHz open drain */
    if(!high() || !(GPIOA->INDR&SDA))return false;
    GPIOA->BCR=SDA;half();GPIOA->BCR=SCL;
    return put((addr<<1)|read);
}
static int8_t end_bus(bool ok){
    if(!powered)return -1;
    GPIOA->BCR=BUS_PINS;half();
    if(!high())return -1;
    GPIOA->BSHR=SDA;half();
    return ok && powered && (GPIOA->INDR&BUS_PINS)==BUS_PINS?0:-1;
}
int8_t sensirion_i2c_hal_write(uint8_t addr,const uint8_t *data,uint8_t n){
    bool ok=begin_bus(addr,false);
    for(int i=0;ok && i<n;i++)ok=put(data[i]);
    return end_bus(ok);
}
int8_t sensirion_i2c_hal_read(uint8_t addr,uint8_t *data,uint8_t n){
    bool ok=begin_bus(addr,true);
    for(int i=0;ok && i<n;i++){
        uint8_t byte=0;bool bit;
        for(int j=0;j<8;j++){
            if(!pulse(true,&bit))return end_bus(false);
            byte=(byte<<1)|bit;
        }
        data[i]=byte;
        ok=pulse(i+1==n,&bit);
    }
    return end_bus(ok);
}
static void suspend_wait(void){
    /* Leave USBFS and its oscillator running. Mask CPU dispatch, use pending
       USB IRQ as the wake event. Verify wake and current on real silicon. */
    SysTick->CTLR=0;
    NVIC_ClearPendingIRQ(USBFS_IRQn);
    NVIC_EnableIRQ(USBFS_IRQn);
    if(!(U->INT_FG&7)) __asm__ volatile("wfi" ::: "memory");
    NVIC_DisableIRQ(USBFS_IRQn);
    SysTick->CTLR=5;
}
extern uint32_t _data[],_edata[],_load[],_bss[],_end[];
__attribute__((used,noreturn)) void run(void){
    uint32_t *from=_load;
    for(uint32_t *p=_data;p<_edata;)*p++=*from++;
    for(uint32_t *p=_bss;p<_end;)*p++=0;
    FLASH->ACTLR=FLASH_ACTLR_LATENCY_2;
    RCC->CFGR0&=~0xf0u; /* 48 MHz undivided HSI */
    RCC->APB2PCENR|=RCC_IOPAEN|RCC_IOPCEN|RCC_AFIOEN;
    GPIOA->BCR=EN|LED_MASK;
    GPIOA->CFGHR=(GPIOA->CFGHR&~0xfff0u)|0x4420;
    GPIOA->CFGLR=(GPIOA->CFGLR&~0xfff000u)|0x222000;
    SysTick->CNT=0;SysTick->CTLR=5;
    portside s={0};portside_off(&s);usb_init();
    uint32_t last=ticks(),now=0,sent=0;
    for(;;){
        service();
        if(cancelled){portside_off(&s);cancelled=false;sent=now-1000;}
        if(asleep){suspend_wait();last=ticks();continue;}
        uint32_t delta=(ticks()-last)/48000;
        if(!delta)continue;
        last+=delta*48000;now+=delta;
        if(!configuration)continue;
        bool updated=step(&s,now,true,false,METERS,PRESSURE_PA,FAST);
        if(cancelled)continue;
        uint32_t led=status_led(&s,now);
        GPIOA->BSHR=((LED_MASK&~led)<<16)|led;
        if(updated || now-sent>=1000){report(&s,now);sent=now;}
    }
}
__attribute__((used,naked,section(".init"))) void _start(void){
    __asm__ volatile(".option push\n.option norelax\ncsrci mstatus,8\nla sp,_stack\ntail run\n.option pop");
}
