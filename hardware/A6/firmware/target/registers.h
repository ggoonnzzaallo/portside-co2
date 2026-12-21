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
static struct { unsigned BCR,CFGHR,BSHR,INDR,AHBPCENR,BSXR,CFGXR,CTLR; } gpio;
#define USBFSD (&regs)
#define RCC (&gpio)
#define GPIOA (&gpio)
#define GPIOC (&gpio)
#define AFIO (&gpio)
#define RCC_USBFS 0x1000
