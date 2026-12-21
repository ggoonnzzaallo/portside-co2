/* Native CDC state test. Registers are plain memory, not a PHY simulation. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "../portside.h"
#include "ch32x035_usb.h"
#define PORTSIDE_LINK_TEST
#define VID 0
#define PID 0
static struct {
    unsigned UEP4_1_MOD,UEP2_3_MOD,UEP0_CTRL_H,UEP1_CTRL_H,UEP2_CTRL_H,UEP3_CTRL_H;
    unsigned UEP0_TX_LEN,UEP1_TX_LEN,UEP3_TX_LEN,INT_FG,INT_EN,INT_ST,MIS_ST;
    unsigned RX_LEN,DEV_ADDR,UDEV_CTRL,BASE_CTRL;
    uintptr_t UEP0_DMA,UEP1_DMA,UEP2_DMA,UEP3_DMA;
} regs;
static struct { unsigned BCR,AHBPCENR,BSXR,CFGXR,CTLR; } gpio;
#define USBFSD (&regs)
#define RCC (&gpio)
#define GPIOA (&gpio)
#define GPIOC (&gpio)
#define AFIO (&gpio)
#define RCC_USBFS 0x1000
static bool power;
void sensor_power(bool on){power=on;}
#include "usb.h"
static void request(unsigned type,unsigned code,unsigned val,unsigned len){
    ep0[0]=type;ep0[1]=code;ep0[2]=val;ep0[3]=val>>8;
    ep0[4]=ep0[5]=0;ep0[6]=len;ep0[7]=len>>8;
    regs.INT_ST=USBFS_UIS_TOKEN_SETUP;regs.RX_LEN=8;transfer();
}
static void ack(void){regs.INT_ST=USBFS_UIS_TOKEN_IN;transfer();}
int main(void){
    usb_init();assert(!configuration && !power);
    request(0x80,6,0x100,8);assert(regs.UEP0_TX_LEN==8 && ep0[7]==64);
    request(0,5,13,0);assert(!regs.DEV_ADDR);ack();assert(regs.DEV_ADDR==13);
    request(0x80,6,0x200,255);assert(regs.UEP0_TX_LEN==64 && ep0[8]==125);
    ack();assert(regs.UEP0_TX_LEN==3 && !remain);ack();
    request(0,9,2,0);assert(regs.UEP0_CTRL_H==STALL && !configuration);
    request(0,9,1,0);assert(!configuration);ack();assert(configuration==1);
    cancelled=false;power=true;
    request(0x21,0x20,0,7);regs.RX_LEN=7;regs.INT_ST=USBFS_UIS_TOG_OK;
    ep0[0]=123;transfer();ack();request(0xa1,0x21,0,7);assert(ep0[0]==123);ack();
    request(0x21,0x22,1,0);ack();assert(dtr);
    assert(regs.UEP1_TX_LEN==10 && notify[1]==0x20 && notify[8]==3);
    regs.INT_ST=USBFS_UIS_TOKEN_IN|1;transfer();
    assert((regs.UEP1_CTRL_H&3)==NAK);
    regs.INT_FG=0;
    for(int i=0;i<3;i++){
        uint8_t addr=((uint8_t[]){0x81,2,0x83})[i];
        request(2,3,0,0); /* endpoint zero cannot be halted */
        assert(regs.UEP0_CTRL_H==STALL);
        ep0[4]=addr;setup();ack();
        assert(halted&endpoint_bit(addr));
        request(0x82,0,0,2); /* GET_STATUS EP0 returns two zeros */
        assert(!ep0[0]);ack();
        ep0[0]=0x82;ep0[1]=0;ep0[4]=addr;ep0[6]=2;setup();
        assert(ep0[0]==1);ack();
        request(2,1,0,0);ep0[4]=addr;setup();ack();assert(!halted);
    }
    request(2,3,0,0);ep0[0]=0x82;ep0[1]=0;ep0[4]=0x87;ep0[6]=2;setup();
    assert(regs.UEP0_CTRL_H==STALL);
    portside s={.state=RUN,.ppm=725,.fresh=true,.last=30000,.sequence=1};
    assert(report(&s,30000,30));assert(!memcmp(tx,"30000,725,0,",12));
    /* No bulk IN token between these events. */
    s.last=60000;s.ppm=1700;s.sequence++;
    assert(report(&s,60000,30));assert(!memcmp(tx,"60000,1700,0,",13));
    fail(&s,125000,TIMEOUT);
    regs.INT_FG=USBFS_UIF_TRANSFER;assert(!report(&s,125000,30));
    assert((regs.UEP3_CTRL_H&3)==NAK);
    regs.INT_FG=0;assert(report(&s,125000,30));
    assert(!memcmp(tx,"125000,0,0,4,2,",15) && regs.UEP3_TX_LEN<64);
    power=true;
    regs.MIS_ST=USBFS_UMS_SUSPEND;regs.INT_FG=USBFS_UIF_SUSPEND;service();
    assert(!power && cancelled && asleep && !regs.UEP3_TX_LEN);
    regs.MIS_ST=0;regs.INT_FG=USBFS_UIF_SUSPEND;service();assert(!asleep && !power);
    request(0,9,0,0);ack();assert(!configuration && !power && !dtr);
    request(0,9,1,0);ack();power=true;regs.INT_FG=USBFS_UIF_BUS_RST;service();
    assert(!configuration && !power && !regs.DEV_ADDR);
    puts("Busy EP3 replacement, halt, serial state, CDC descriptors, address, configuration, line coding, report, suspend, deconfigure and reset passed.");
}
