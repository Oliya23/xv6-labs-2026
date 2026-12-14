//2.2
#include "kernel/types.h"
#include "user/user.h"

int
main(int argc, char *argv[])
{
    volatile int x;

    for(;;) {
        for(x = 0; x < 10000; x++) {
        }

        pause(1);
    }

    exit(0);
}