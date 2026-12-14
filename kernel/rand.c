
#include "types.h"
#include "param.h"
#include "memlayout.h"
#include "riscv.h"
#include "spinlock.h"
#include "defs.h"

struct spinlock randlock;
static uint32 rng_state = 123456;  // Replace with last 6 digits of student ID

void
randinit(void)
{
    initlock(&randlock, "rand");

    if(rng_state == 0)
        rng_state = 1;
}

uint
rand(void)
{
    acquire(&randlock);

    uint32 x = rng_state;

    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;

    rng_state = x;

    release(&randlock);

    return x;
}
