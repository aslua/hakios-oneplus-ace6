#include "main_sample24.inc"
/* The processes this library serves. bundle is the application whose compression preference has to
   be set before QuartzCore picks a surface format, NULL for a daemon that has no bundle of its own.
   baseline is the SB26 library, NULL where it would load and return without doing anything.
   switch_value stands in for ANNIBALE_SB_METAL where no launchd job can carry it: MercuryPoster is an
   ExtensionKit service started by xpcproxy, so its inject.conf line is its switch, and its stderr
   goes nowhere, so the outcome is put in the kernel log as well. */
struct metal_target { const char *process; const char *bundle; const char *baseline; const char *switch_value; };
static const struct metal_target metal_targets[] = {
    { "SpringBoard", "com.apple.springboard", NULL, NULL },
    { "backboardd", NULL, NULL, NULL },
    { "iconservicesagent", NULL, NULL, NULL },
    { "MercuryPosterExtension", NULL, NULL, "1" },
};
static const struct metal_target *metal_target(const char *process)
{
    for (unsigned i = 0; process && i < sizeof(metal_targets) / sizeof(metal_targets[0]); i++)
        if (!strcmp(process, metal_targets[i].process)) return &metal_targets[i];
    return NULL;
}
static void report_queue24(const char *phase, int sec)
{
    char line[180];
    snprintf(line,sizeof(line),"queue24: %s[%d] phase=%s scheduled=%d tick=%llu\n",
        getprogname(), getpid(), phase, sec, (unsigned long long)mach_absolute_time());
    sysctlbyname("kern.annibale.say",NULL,NULL,line,strlen(line)+1);
}

/* The original SB26 constructor runs after optional process-local registration. */
static void run_sequence(const char *process, const char *build, const char *flag)
{
    const struct metal_target *target = metal_target(process);
    if (!target) return;
    if (target->switch_value) flag = target->switch_value;
    if (build && !strcmp(build, "24B156") && flag && !strcmp(flag,"1") &&
        (!strcmp(process,"SpringBoard") || !strcmp(process,"backboardd"))) {
        if (!strcmp(process,"SpringBoard")) {
            if (pthread_main_np()) main24=mach_thread_self();
            dispatch_queue_t q=dispatch_queue_create("ace6.main.sample",DISPATCH_QUEUE_SERIAL);
            for (int t=6;t<=78;t+=12) {
                dispatch_after(dispatch_time(DISPATCH_TIME_NOW,(int64_t)t*NSEC_PER_SEC),q,^{sample_main24(t);});
            }
            dispatch_release(q);
        }
        report_queue24("init",0);
        for (int delay=1; delay<=81; delay+=4) {
            dispatch_after(dispatch_time(DISPATCH_TIME_NOW,(int64_t)delay*NSEC_PER_SEC),
                           dispatch_get_global_queue(QOS_CLASS_UTILITY,0), ^{
                report_queue24("worker",delay);
                dispatch_async(dispatch_get_main_queue(), ^{ report_queue24("main",delay); });
            });
        }
        for (int sec=2; sec<=62; sec+=10) {
            dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)sec*NSEC_PER_SEC),
                           dispatch_get_main_queue(), ^{
                @autoreleasepool {
                    @try {
                        report_queue24("query",sec);
                        id<MTLDevice> dev = MTLCreateSystemDefaultDevice();
                        void *air = dlopen("/hakios/lib/libannibaleair.dylib", RTLD_NOLOAD | RTLD_NOW);
                        report_queue24("returned",sec);
                        char report[320];
                        snprintf(report,sizeof(report),"metal24: %s[%d] t=%d class=%s name=%s air_loaded=%d registry=%llu\n",
                            getprogname(),getpid(),sec,dev ? object_getClassName(dev) : "nil",
                            dev.name.UTF8String ?: "nil",air != NULL,(unsigned long long)dev.registryID);
                        if (air) dlclose(air);
                        sysctlbyname("kern.annibale.say",NULL,NULL,report,strlen(report)+1);
                        [dev release];
                    } @catch (NSException *e) { report_queue24("exception",sec); registration_exception(e); }
                }
            });
        }
        return;
    }
    registration_skipped(build,flag);
    {
        char line[160];
        snprintf(line, sizeof(line), "sbmetal26: %s[%d] registration device=%d\n", process, getpid(), held_device != nil);
        sysctlbyname("kern.annibale.say", NULL, NULL, line, strlen(line) + 1);
    }
    if (target->baseline) load_baseline(target->baseline);
}
