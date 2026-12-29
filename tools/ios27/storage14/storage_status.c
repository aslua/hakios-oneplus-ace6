#include <sys/types.h>
#include <sys/sysctl.h>
#include <sys/stat.h>
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <unistd.h>
#include <string.h>
#include <dirent.h>
static void check(int t){
 int mib[]={CTL_KERN,KERN_PROC,KERN_PROC_ALL,0};
 size_t n=0;
 if(sysctl(mib,4,NULL,&n,NULL,0)==0&&n>0&&n<16000000){
  n+=64*sizeof(struct kinfo_proc);
  struct kinfo_proc *p=malloc(n);
  if(p&&sysctl(mib,4,p,&n,NULL,0)==0){
   int count=0;
   for(size_t i=0;i<n/sizeof(*p);i++){
    const char *name=p[i].kp_proc.p_comm;
    if(strcmp(name,"securityd")&&strcmp(name,"keybagd")&&strcmp(name,"trustd"))continue;
    count++;
    dprintf(2,"status12 t=%d proc=%s pid=%d uid=%u state=%d\n",t,name,p[i].kp_proc.p_pid,p[i].kp_eproc.e_ucred.cr_uid,p[i].kp_proc.p_stat);
   }
   dprintf(2,"status12 t=%d matching=%d\n",t,count);
  }else dprintf(2,"status12 t=%d process-error=%d\n",t,errno);
  free(p);
 }else dprintf(2,"status12 t=%d sysctl-error=%d\n",t,errno);
 struct stat s; if(!lstat("/private/var/Keychains/keychain-2.db",&s)) dprintf(2,"status12 t=%d db inode=%llu owner=%u:%u mode=%o\n",t,(unsigned long long)s.st_ino,s.st_uid,s.st_gid,s.st_mode&07777);
 const char *paths[]={"/private/var/Keychains","/private/var/mobile/Library/Keychains","/private/var/root/Library/Keychains","/private/var/db/securityd",NULL};
 for(int i=0;paths[i];i++){
  struct stat st={0}; int e=lstat(paths[i],&st)?errno:0;
  DIR *d=!e&&S_ISDIR(st.st_mode)?opendir(paths[i]):NULL;
  int db=-1;
  if(d){db=0;struct dirent *ent;while((ent=readdir(d))){size_t l=strlen(ent->d_name);if(l>=3&&!strcmp(ent->d_name+l-3,".db"))db++;}closedir(d);}
  dprintf(2,"status12 t=%d path=%s err=%d owner=%u:%u mode=%o dbcount=%d\n",t,paths[i],e,st.st_uid,st.st_gid,st.st_mode&07777,db);
 }
}
int main(void){for(int t=0;t<=25;t+=5){if(t)sleep(5);check(t);}return 0;}
