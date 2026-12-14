
#include "kernel/types.h"
#include "kernel/param.h"
#include "kernel/pinfo.h"
#include "user/user.h"

int
main(int argc, char *argv[])
{
    if(argc < 3) {
        printf("Usage: schedtest T workload[:tickets]...\n");
        exit(1);
    }

    int T = atoi(argv[1]);
    int nwork = argc - 2;

    if(nwork > NPROC) {
        printf("Too many workloads\n");
        exit(1);
    }

    int pids[NPROC];
    char *workloads[NPROC];
    int tickets[NPROC];

    // Parse workload arguments
    for(int i = 0; i < nwork; i++) {
        workloads[i] = argv[2 + i];
        tickets[i] = -1;

        char *colon = strchr(workloads[i], ':');

        if(colon != 0) {
            *colon = '\0';
            tickets[i] = atoi(colon + 1);

            if(tickets[i] < 1 || tickets[i] > 1000) {
                printf("Invalid tickets: %s\n", colon + 1);
                exit(1);
            }
        }
    }

    // Start all workloads
    for(int i = 0; i < nwork; i++) {
        int pid = fork();

        if(pid < 0) {
            printf("fork failed\n");
            exit(1);
        }

        if(pid == 0) {
            if(tickets[i] != -1) {
                if(settickets(tickets[i]) < 0) {
                    printf("settickets failed\n");
                    exit(1);
                }
            }

            char *child_argv[] = {workloads[i], 0};
            exec(workloads[i], child_argv);

            printf("exec failed\n");
            exit(1);
        }

        pids[i] = pid;
    }

    // Let workloads run for T ticks
    pause(T);

    // Collect process information
    struct pinfo info[NPROC];

    if(getpinfo(info, NPROC) < 0) {
        printf("getpinfo failed\n");
        exit(1);
    }

    // Print only our child processes
    printf("PID\tNAME\tTICKETS\tRTICKS\tNSCHED\n");

    for(int i = 0; i < nwork; i++) {
        for(int j = 0; j < NPROC; j++) {
            if(info[j].pid == pids[i]) {
                printf("%d\t%s\t%d\t%d\t%d\n",
                       info[j].pid,
                       info[j].name,
                       info[j].tickets,
                       info[j].rticks,
                       info[j].nsched);
                break;
            }
        }
    }

    // Kill every child
    for(int i = 0; i < nwork; i++)
        kill(pids[i]);

    // Reap every child
    for(int i = 0; i < nwork; i++)
        wait(0);

    exit(0);
}
