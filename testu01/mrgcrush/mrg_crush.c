#include "unif01.h"
#include "ulec.h"
#include "bbattery.h"
#include <stdio.h>
extern int bbattery_NTests;
int main(void){
  unif01_Gen *g = ulec_CreateMRG32k3a(12345.,12345.,12345.,12345.,12345.,12345.);
  bbattery_Crush(g);
  int co=0; for(int j=0;j<bbattery_NTests;j++) if(bbattery_pVal[j]>=0.0) co++;
  printf("\nNOMINAL_SLOTS %d COMPUTED %d\n", bbattery_NTests, co);
  return 0;
}
