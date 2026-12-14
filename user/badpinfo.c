#include "kernel/types.h"
#include "kernel/pinfo.h"
#include "user/user.h"

int
main(void)
{
    int result = getpinfo((struct pinfo *)0xdeadbeef, 5);

    printf("getpinfo returned %d\n", result);

    exit(0);
}