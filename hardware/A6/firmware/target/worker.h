/* USB service runs synchronously at bus yields. Hardware shutdown is
   immediate. Commit counters, errors and samples only for completed work. */
static bool worker(portside *s,uint32_t now,uint16_t meters,uint32_t pa,bool fast){
    portside next=*s;
    bool changed=step(&next,now,true,false,meters,pa,fast);
    if(cancelled)return false;
    *s=next;
    return changed;
}
