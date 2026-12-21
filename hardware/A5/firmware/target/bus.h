void sensor_power(bool on){
    GPIOA->CFGHR=(GPIOA->CFGHR&~0xff00u)|0x4400; /* floating inputs first */
    GPIOA->BCR=BUS_PINS;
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
/* X0 has no general-purpose open drain. The output latches stay zero.
   A released pin is a floating input, pulled up by R3/R4 on VSENS. */
static void lines(uint32_t selection,bool release){
    if(!powered) return;
    uint32_t mask=((selection&SCL)?0x0f00u:0) | ((selection&SDA)?0xf000u:0);
    GPIOA->CFGHR=(GPIOA->CFGHR&~mask)|((release?0x4400u:0x2200u)&mask);
}
static bool high(void){
    if(!powered)return false;
    uint32_t start=ticks();
    lines(SCL,true);
    while(powered && !(GPIOA->INDR&SCL)){
        service();
        if(ticks()-start>=48000)return false;
    }
    half();return powered;
}
static bool pulse(bool one,bool *bit){
    lines(SDA,one);
    half();if(!high())return false;
    *bit=(GPIOA->INDR&SDA)!=0;
    lines(SCL,false);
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
    lines(BUS_PINS,true);
    if(!high() || !(GPIOA->INDR&SDA))return false;
    lines(SDA,false);half();lines(SCL,false);if(!powered)return false;
    return put((addr<<1)|read);
}
static int8_t end_bus(bool ok){
    if(!powered)return -1;
    lines(BUS_PINS,false);half();
    if(!high())return -1;
    lines(SDA,true);half();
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
