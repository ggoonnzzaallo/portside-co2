/* CDC ACM, device 1.1 full speed, bus powered. No string indexes or remote wake. */
#if !defined(PORTSIDE_LINK_TEST) && (!VID || !PID || VID>=65535 || PID>=65535)
#error Supply assigned VID and PID
#endif
static const uint8_t device[]={
    18,1,0x10,1,2,0,0,64,VID&255,VID>>8,PID&255,PID>>8,5,0,0,0,0,1
};
static const uint8_t config[]={
    9,2,67,0,2,1,0,0x80,125,
    9,4,0,0,1,2,2,1,0, 5,0x24,0,0x10,1, 5,0x24,1,0,1,
    4,0x24,2,2, 5,0x24,6,0,1, 7,5,0x81,3,16,0,16,
    9,4,1,0,2,10,0,0,0, 7,5,0x02,2,64,0,0, 7,5,0x83,2,64,0,0
};
_Static_assert(sizeof(config)==67 && sizeof(device)==18,"descriptor lengths");
static uint8_t line_coding[7]={0,0xc2,1,0,0,0,8};
static uint8_t configuration, address, next_config, zeros[2];
static bool change_address, change_config, expect_line, dtr, asleep, cancelled;
static const uint8_t *cursor;
static unsigned remain;
static uint8_t ep0[64] __attribute__((aligned(4)));
static uint8_t notify[16] __attribute__((aligned(4)));
static uint8_t sink[64] __attribute__((aligned(4)));
static uint8_t tx[64] __attribute__((aligned(4)));
#define U USBFSD
#define NAK USBFS_UEP_T_RES_NAK
#define STALL (USBFS_UEP_T_RES_STALL|USBFS_UEP_R_RES_STALL)
static uint8_t ep_status[2];
static uint8_t halted;
static bool notify_pending;
static uint32_t cookie, parse_cookie;
static unsigned chars;
static bool sync_due;
/* CDC host sends !hhhhhhhh followed by LF. Frames may span OUT transfers.
   This only timestamps the stream. It cannot change device settings. */
static void reset_sync(void){cookie=parse_cookie=chars=0;sync_due=false;}
static void consume(unsigned n){
    if(!configuration || !dtr || n>sizeof(sink)){chars=0;return;}
    for(unsigned i=0;i<n;i++){
        uint8_t c=sink[i];
        if(c=='!'){chars=1;parse_cookie=0;continue;}
        if(chars==9 && c=='\n' && parse_cookie){
            cookie=parse_cookie;sync_due=true;chars=0;continue;
        }
        if(chars<1 || chars>8){chars=0;continue;}
        unsigned d;
        if(c>='0' && c<='9') d=c-'0';
        else if(c>='a' && c<='f') d=10+c-'a';
        else {chars=0;continue;}
        parse_cookie=(parse_cookie<<4)|d;chars++;
    }
}
static unsigned endpoint_bit(unsigned ep){
    switch(ep){case 0x81:return 1;case 0x02:return 2;case 0x83:return 4;default:return 0;}
}
static void barrier(void){
#ifdef __riscv
    __asm__ volatile("fence iorw,iorw" ::: "memory");
#else
    __asm__ volatile("" ::: "memory");
#endif
}
static void notify_state(void){
    if(!configuration || !notify_pending || (halted&1) ||
       (U->UEP1_CTRL_H&USBFS_UEP_T_RES_MASK)!=NAK)return;
    const uint8_t msg[10]={0xa1,0x20,0,0,0,0,2,0,dtr?3:0,0};
    for(unsigned i=0;i<10;i++)notify[i]=msg[i];
    U->UEP1_TX_LEN=10;barrier();notify_pending=false;
    U->UEP1_CTRL_H&=~USBFS_UEP_T_RES_MASK;
}
static void halt_ep(unsigned bit,bool on){
    if(on)halted|=bit;else halted&=~bit;
    if(bit==1){U->UEP1_CTRL_H=on?USBFS_UEP_T_RES_STALL:NAK;
        notify_pending=true;notify_state();}
    if(bit==2){chars=0;U->UEP2_CTRL_H=on?USBFS_UEP_R_RES_STALL:USBFS_UEP_R_RES_ACK;}
    if(bit==4){U->UEP3_CTRL_H=on?USBFS_UEP_T_RES_STALL:NAK;U->UEP3_TX_LEN=0;}
}
static void stop_load(void){
    sensor_power(false);
    GPIOA->BCR=LED_MASK;
    cancelled=true;reset_sync();
    if(!(halted&4))U->UEP3_CTRL_H=(U->UEP3_CTRL_H&USBFS_UEP_T_TOG)|NAK;
    U->UEP3_TX_LEN=0;
}
static void endpoints(void){
    halted=0;notify_pending=false;
    U->UEP4_1_MOD=USBFS_UEP1_TX_EN;
    U->UEP2_3_MOD=USBFS_UEP2_RX_EN|USBFS_UEP3_TX_EN;
    U->UEP0_DMA=(uintptr_t)ep0;U->UEP1_DMA=(uintptr_t)notify;
    U->UEP2_DMA=(uintptr_t)sink;U->UEP3_DMA=(uintptr_t)tx;
    U->UEP0_CTRL_H=NAK;U->UEP1_CTRL_H=NAK;
    U->UEP2_CTRL_H=configuration?USBFS_UEP_R_RES_ACK:USBFS_UEP_R_RES_NAK;
    U->UEP3_CTRL_H=NAK;U->UEP1_TX_LEN=U->UEP3_TX_LEN=0;
}
static void usb_init(void){
    RCC->AHBPCENR|=RCC_USBFS;
    GPIOC->BSXR=2;
    GPIOC->CFGXR=(GPIOC->CFGXR&~255u)|0x84; /* PC16 floating, PC17 IPU */
    U->BASE_CTRL=0;
    endpoints();
    U->DEV_ADDR=0; U->INT_FG=255;
    U->UDEV_CTRL=USBFS_UD_PD_DIS|USBFS_UD_PORT_EN;
    U->INT_EN=USBFS_UIE_TRANSFER|USBFS_UIE_BUS_RST|USBFS_UIE_SUSPEND;
    U->BASE_CTRL=USBFS_UC_DEV_PU_EN|USBFS_UC_INT_BUSY|USBFS_UC_DMA_EN;
    AFIO->CTLR=(AFIO->CTLR&~15u)|0xcc; /* enable pads, 3.3 V PHY and DP 1k5 */
}
static void packet(unsigned toggle){
    unsigned n=remain<64?remain:64;
    for(unsigned i=0;i<n;i++) ep0[i]=*cursor++;
    remain-=n;
    U->UEP0_TX_LEN=n;
    U->UEP0_CTRL_H=toggle|USBFS_UEP_R_TOG;
}
static uint16_t le(const uint8_t *p){return p[0]|(uint16_t)p[1]<<8;}
static void setup(void){
    unsigned val=le(ep0+2),idx=le(ep0+4),len=le(ep0+6);
    unsigned rt=ep0[0],req=ep0[1];
    remain=0;cursor=zeros;change_address=change_config=expect_line=false;
    if(rt==0x80 && req==6 && val==0x100){cursor=device;remain=sizeof(device);}
    else if(rt==0x80 && req==6 && val==0x200){cursor=config;remain=sizeof(config);}
    else if(rt==0 && req==5 && val<128 && !len && !idx){address=val;change_address=true;}
    else if(rt==0 && req==9 && val<=1 && !len && !idx){next_config=val;change_config=true;}
    else if(rt==0x80 && req==8){cursor=&configuration;remain=1;}
    else if(req==0 && val==0 && len==2 && ((rt==0x80 && !idx) ||
            (rt==0x81 && configuration && idx<2))){remain=2;}
    else if(rt==0x82 && req==0 && !val && len==2 &&
            (idx==0 || idx==0x80 || (configuration && endpoint_bit(idx)))){
        ep_status[0]=(halted&endpoint_bit(idx))!=0;
        cursor=ep_status;remain=2;
    }
    else if(rt==0x81 && req==10 && configuration && !val && idx<2 && len==1){remain=1;}
    else if(rt==1 && req==11 && configuration && !val && idx<2 && !len){
        /* Reset only this interface, even when reselecting alternate zero. */
        if(idx==0)halt_ep(1,false);
        else {halt_ep(2,false);halt_ep(4,false);}
    }
    else if(rt==0xa1 && req==0x21 && configuration && !val && len==7 && !idx){cursor=line_coding;remain=7;}
    else if(rt==0x21 && req==0x22 && configuration && val<=3 && !idx && !len){
        dtr=(val&1)!=0;if(!dtr)reset_sync();
        notify_pending=true;notify_state();
        if(!dtr && !(halted&4)) U->UEP3_CTRL_H=(U->UEP3_CTRL_H&USBFS_UEP_T_TOG)|NAK;
    }else if(rt==0x21 && req==0x20 && configuration && !val && !idx && len==7){
        expect_line=true;U->UEP0_CTRL_H=USBFS_UEP_R_TOG|NAK;return;
     }else if(rt==2 && (req==1 || req==3) && !val && !len && configuration &&
             endpoint_bit(idx)){
        halt_ep(endpoint_bit(idx),req==3);
    }else {U->UEP0_CTRL_H=STALL;return;}
    if(remain>len)remain=len;
    packet(USBFS_UEP_T_TOG);
}
static void transfer(void){
    unsigned st=U->INT_ST;
    switch(st&(USBFS_UIS_TOKEN_MASK|USBFS_UIS_ENDP_MASK)){
    case USBFS_UIS_TOKEN_SETUP:
        if(U->RX_LEN==8) setup();else U->UEP0_CTRL_H=STALL;
        break;
    case USBFS_UIS_TOKEN_IN:
        if(remain){packet((U->UEP0_CTRL_H^USBFS_UEP_T_TOG)&USBFS_UEP_T_TOG);break;}
        if(change_address){U->DEV_ADDR=address;change_address=false;}
        if(change_config){
            stop_load();configuration=next_config;change_config=dtr=false;
            endpoints();
        }
        U->UEP0_CTRL_H=USBFS_UEP_R_TOG|NAK;
        break;
    case USBFS_UIS_TOKEN_OUT:
        if(!(st&USBFS_UIS_TOG_OK))break;
        if(expect_line && U->RX_LEN==7){
            for(int i=0;i<7;++i)line_coding[i]=ep0[i];
            expect_line=false;packet(USBFS_UEP_T_TOG);
        }else U->UEP0_CTRL_H=expect_line?STALL:NAK;
        break;
    case USBFS_UIS_TOKEN_OUT|2:
        if((st&USBFS_UIS_TOG_OK) && !(halted&2)){
            consume(U->RX_LEN);
            U->UEP2_CTRL_H^=USBFS_UEP_R_TOG;
        }
        break;
    case USBFS_UIS_TOKEN_IN|1:
        if(!(halted&1)){
            U->UEP1_CTRL_H=((U->UEP1_CTRL_H^USBFS_UEP_T_TOG)&USBFS_UEP_T_TOG)|NAK;
            notify_state();
        }
        break;
    case USBFS_UIS_TOKEN_IN|3:
        if(halted&4)break;
        U->UEP3_CTRL_H=((U->UEP3_CTRL_H^USBFS_UEP_T_TOG)&USBFS_UEP_T_TOG)|NAK;break;
    }
}
/* Serialized foreground service, also called while waiting for I2C. */
static void service(void){
    uint8_t f=U->INT_FG;
    if(f&USBFS_UIF_BUS_RST){
        stop_load();configuration=0;asleep=dtr=expect_line=change_config=change_address=false;
        U->DEV_ADDR=0;endpoints();U->INT_FG=255;return;
    }
    if(f&USBFS_UIF_TRANSFER){transfer();U->INT_FG=USBFS_UIF_TRANSFER;}
    if(f&USBFS_UIF_SUSPEND){
        U->INT_FG=USBFS_UIF_SUSPEND;
        for(volatile unsigned i=0;i<120;i++){}
        asleep=(U->MIS_ST&USBFS_UMS_SUSPEND)!=0;
        if(asleep)stop_load();
    }
}
static unsigned digits(uint8_t *dst,unsigned i,unsigned n){
    if(n>=10)i=digits(dst,i,n/10);
    dst[i++]='0'+n%10;return i;
}
/* Complete formatting before disarming EP3. Check engine-idle AND pending
   events in one snapshot. An older IN may be active despite the NAK. */
static bool report(const portside *s,uint32_t now,unsigned interval){
    if(!dtr || !configuration || asleep || cancelled || (halted&4))return false;
    uint32_t age=now-s->last;
    bool valid=s->fresh && s->state==RUN && s->error==OK &&
               age<(interval==5?12000u:STALE_MS);
    unsigned fields[]={now,valid?s->ppm:0,valid?age:0,s->state,s->error,
                       valid && s->ppm>=400 && s->ppm<=2000,s->retries,
                       valid?s->light.shown:0,s->sequence,interval,cookie};
    /* At most 48 digits + 10 separators + CRLF. */
    uint8_t frame[64];
    unsigned i=0;
    for(int j=0;j<11;j++){i=digits(frame,i,fields[j]);frame[i++]=(j==10?'\r':',');}
    frame[i++]='\n';
    U->UEP3_CTRL_H=(U->UEP3_CTRL_H&USBFS_UEP_T_TOG)|NAK;
    barrier();
    uint8_t f=U->INT_FG;
    if(!(f&USBFS_U_SIE_FREE) || (f&(USBFS_UIF_TRANSFER|USBFS_UIF_BUS_RST|USBFS_UIF_SUSPEND)))
        return false;
    for(unsigned j=0;j<i;j++)tx[j]=frame[j];
    U->UEP3_TX_LEN=i;barrier();
    U->UEP3_CTRL_H&=~USBFS_UEP_T_RES_MASK;
    sync_due=false;
    return true;
}
