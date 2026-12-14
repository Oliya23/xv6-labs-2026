#include "kernel/types.h"
#include "kernel/param.h"
#include "kernel/pinfo.h"
#include "user/user.h"

char*
state_name(int state)
{
    switch(state) {
    case 0: return "UNUSED";
    case 1: return "USED";
    case 2: return "SLEEPING";
    case 3: return "RUNNABLE";
    case 4: return "RUNNING";
    case 5: return "ZOMBIE";
    default: return "UNKNOWN";
    }
}
int
main(int argc, char *argv[])
{
    struct pinfo info[NPROC];

    if(getpinfo(info, NPROC) < 0) {
        printf("ps: getpinfo failed\n");
        exit(1);
    }

    printf("PID\tSTATE\tNAME\tTICKETS\tRTICKS\tNSCHED\n");

    for(int i = 0; i < NPROC; i++) {
        if(info[i].pid != 0) {
            printf("%d\t%d\t%s\t%d\t%d\t%d\n",
                   info[i].pid,
                   info[i].state,
                   info[i].name,
                   info[i].tickets,
                   info[i].rticks,
                   info[i].nsched);
        }
    }

    exit(0);
}