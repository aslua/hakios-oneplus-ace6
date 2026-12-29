#include <mach/mach.h>
#include <pthread.h>
#include <ptrauth.h>
static thread_t main24;
static void sample_main24(int sec)
{
    unsigned frames=0;
    size_t n=sizeof(frames);
    int rc=sysctlbyname("kern.annibale.frames",&frames,&n,NULL,0);
    char buf[240];
    arm_thread_state64_t state={0};
    mach_msg_type_number_t count=ARM_THREAD_STATE64_COUNT;
    kern_return_t kr=main24 ? thread_get_state(main24,ARM_THREAD_STATE64,(thread_state_t)&state,&count) : KERN_INVALID_ARGUMENT;
    snprintf(buf,sizeof(buf),"stack24: t=%d frames=%d state=%d\n",sec,rc?-1:(int)frames,kr);
    sysctlbyname("kern.annibale.say",NULL,NULL,buf,strlen(buf)+1);
    if (kr!=KERN_SUCCESS || count!=ARM_THREAD_STATE64_COUNT) return;
    uintptr_t pc=arm_thread_state64_get_pc(state), fp=arm_thread_state64_get_fp(state);
    uintptr_t sp=arm_thread_state64_get_sp(state);
    // Read only this process's frame records without stopping the UI thread.
    for (int i=0;i<14 && pc;i++) {
        Dl_info info={0};
        if (!dladdr((void*)pc,&info) || !info.dli_fname) break;
        const char *name=strrchr(info.dli_fname,'/');
        snprintf(buf,sizeof(buf),"stack24: t=%d #%d %.52s+0x%lx %.76s\n",sec,i,
            name?name+1:info.dli_fname,(unsigned long)(pc-(uintptr_t)info.dli_fbase),
            info.dli_sname?info.dli_sname:"?");
        sysctlbyname("kern.annibale.say",NULL,NULL,buf,strlen(buf)+1);
        if (!sp || fp<sp || fp-sp>8*1024*1024 || (fp&15)) break;
        uintptr_t record[2]={0};
        vm_size_t got=0;
        if (vm_read_overwrite(mach_task_self(),fp,sizeof(record),(vm_address_t)record,&got)!=KERN_SUCCESS || got!=sizeof(record)) break;
        pc=(uintptr_t)ptrauth_strip((void*)record[1],ptrauth_key_return_address);
        if (record[0]<=fp) break;
        fp=record[0];
    }
}
