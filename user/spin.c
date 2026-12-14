#include "kernel/types.h"
#include "user/user.h"

int
main(int argc, char *argv[])
{
    volatile int x = 0;

    for(;;) {
        x++;
    }

    exit(0);
}