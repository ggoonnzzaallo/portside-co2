/* A USB event preempts the first I2C service point in the production worker. */
#include "registers.h"
#define SCL (1u<<10)
#define SDA (1u<<11)
#define BUS_PINS (SCL|SDA)
#define EN (1u<<9)
static bool powered;
static uint32_t ticks(void){static uint32_t x;return x+=10;}
#include "usb.h"
#include "bus.h"
#include "worker.h"
int main(void){
    usb_init();
    for(int phase_i=0;phase_i<2;phase_i++)
    for(int event=0;event<3;event++)
    for(int prior=0;prior<2;prior++){
        portside s={.retries=prior,.error=prior?BUS:OK,.sequence=99};
        for(unsigned j=0;j<4;j++){
            configuration=1;asleep=cancelled=false;
            regs.INT_FG=regs.MIS_ST=0;
            unsigned t=2000*j;
            worker(&s,t,0,0,false);
            worker(&s,t+1000,0,0,false);
            assert(powered && s.state==STARTING);
            if(phase_i){s.state=RUN;s.last=t+500;s.poll=t+500;}
            if(!event){regs.INT_FG=USBFS_UIF_SUSPEND;regs.MIS_ST=USBFS_UMS_SUSPEND;}
            if(event==1)regs.INT_FG=USBFS_UIF_BUS_RST;
            if(event==2){change_config=true;next_config=0;
                regs.INT_ST=USBFS_UIS_TOKEN_IN;regs.INT_FG=USBFS_UIF_TRANSFER;}
            assert(!worker(&s,t+1060,0,0,false));
            assert(cancelled && !powered);
            portside_pause(&s);cancelled=false;
            assert(s.state==OFF && s.retries==prior && s.error==(prior?BUS:OK));
            assert(!s.fresh && s.sequence==99);
        }
    }
    portside fault={0};fail(&fault,0,BUS);fail(&fault,1,BUS);fail(&fault,2,BUS);
    portside_pause(&fault);assert(fault.state==LATCHED && fault.error==BUS);
    configuration=1;asleep=cancelled=false;dtr=true;regs.INT_FG=USBFS_U_SIE_FREE;
    cookie=UINT32_MAX;fault.sequence=UINT32_MAX;
    assert(report(&fault,UINT32_MAX,30));
    assert(regs.UEP3_TX_LEN<64 && strstr((char*)tx,",4294967295,30,4294967295\r\n"));
    puts("48 integrated USB interruptions, genuine fault latch and max sync counter passed.");
}
