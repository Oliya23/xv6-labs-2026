#ifndef PINFO_H
#define PINFO_H

struct pinfo {
  int pid;
  int state;
  char name[16];
  int nsyscall;
  int rticks;
  int nsched;
  int tickets;
};

#endif