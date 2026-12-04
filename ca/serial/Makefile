# Serial 3D tissue-growth CA with emulated P-processor random-number
# streams (serial | leap | block | mrg; see rng_emul.f90).
#
#   make NPX=128 NPY=128 NPZ=128     # global array (NPZ divisible by P)
#   ./product                        # reads cell3d.data and rng.data
#
# After changing the size: "make clean" first.
FC       = gfortran
FFLAGS   = -O2 -std=legacy
F90FLAGS = -O2
NPX ?= 128
NPY ?= 128
NPZ ?= 128

OBJS = prng_streams.o rng_emul.o main3d.o data3d.o crl3d.o scramble3d.o \
       stay3d.o moveft3d.o movdir3d.o growft3d.o movetr3d.o movetd3d.o \
       growtr3d.o growtd3d.o sgl3d.o spr3d.o stp3d.o growtu3d.o \
       movetu3d.o ecl3d.o

product: $(OBJS)
	$(FC) -o $@ $(OBJS)

size.inc: Makefile
	printf '      parameter (npx=%d, npy=%d, npz=%d)\n' $(NPX) $(NPY) $(NPZ) > size.inc

main3d.o: main3d.f size.inc
	$(FC) $(FFLAGS) -c $<

%.o: %.f
	$(FC) $(FFLAGS) -c $<

prng_streams.o: prng_streams.f90
	$(FC) $(F90FLAGS) -c $<

rng_emul.o: rng_emul.f90 prng_streams.o
	$(FC) $(F90FLAGS) -c $<

clean:
	rm -f *.o *.mod product size.inc

.PHONY: clean
