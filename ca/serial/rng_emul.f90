!=======================================================================
! rng_emul.f90 : random-number layer for the SERIAL 3D tissue-growth
!                code that emulates the random-number streams of a
!                P-processor slab decomposition (replaces randmze.f and
!                randmlc.f of the serial code).
!
! The cellular array is divided into P slabs of npz/P planes along z,
! as in the MPI code.  Every random number drawn on behalf of a cell
! comes from the stream of the virtual processor (slab) that owns the
! cell: growft3d sets iown from the cell's z, moveft3d from the plane
! being processed (movdir3d inherits it).  Global operations (initial
! seeding, row/column/plane scrambling) use virtual processor 1.
! The only thing that differs between arms is therefore the streams.
!
! Arms (rng.data, line 1):
!   serial  one MLCG stream (P is ignored and set to 1); identical to
!           the original randmlc.f
!   leap    leaping: processor r = 0..P-1 starts at a^r * y1 and uses
!           A = a^P mod m  (exactly as the MPI code's randmze/randmlc)
!   block   block splitting: processor r uses a, starting at a^(rL) * y1
!   mrg     MRG32k3a, processor r uses RngStreams stream k*P + r
!
! Replicates (MLCG arms): replicate k starts from y1(k) = a^(k*P*L) y1,
! i.e. consecutive disjoint segments of length P*L of the MLCG cycle,
! the same segments for serial, leap and block.
!
! rng.data:
!   leap        ! arm: serial | leap | block | mrg
!   16          ! P: number of virtual processors (must divide npz)
!   123         ! y1: base seed of the MLCG arms
!   0           ! k: replicate index
!   6000000     ! L: block length per virtual processor (also the
!               !    replicate spacing P*L of the MLCG arms)
!
! Output: u = x / m evaluated in double precision (the original randmlc.f
! used single precision; see randmlc below); MRG32k3a: native double.
!=======================================================================
module rng_emul_state
  use, intrinsic :: iso_fortran_env, only: int64, real64
  implicit none
  integer, parameter :: ARM_SERIAL = 0, ARM_LEAP = 1, ARM_BLOCK = 2, ARM_MRG = 3, ARM_SERIALB = 4
  integer(int64), parameter :: MM = 2147483647_int64, AA = 62089911_int64
  integer :: arm = ARM_SERIAL, rep = 0, np = 1, npseg = 1
  integer(int64) :: y1 = 123_int64, blen = 0_int64, mult = AA
  integer(int64), allocatable :: st(:), cnt(:)
  real(real64) :: denom
  character(len=8) :: armname = 'serial'
  integer(int64) :: nones = 0
contains
  pure function powmod(a, e) result(r)
    integer(int64), intent(in) :: a, e
    integer(int64) :: r, b, k
    r = 1_int64; b = modulo(a, MM); k = e
    do while (k > 0)
      if (iand(k, 1_int64) == 1_int64) r = modulo(r*b, MM)
      b = modulo(b*b, MM)
      k = ishft(k, -1)
    end do
  end function powmod
end module rng_emul_state

subroutine randmze(iseed)
  use rng_emul_state
  use prng_streams, only: prng_init, PRNG_MRG
  implicit none
  integer(int64), intent(inout) :: iseed
  integer :: iown, nvp, ios, r
  common /vproc/ iown, nvp
  integer(int64) :: ndiv(6), nmig(6)
  common /dircnt/ ndiv, nmig
  character(len=16) :: word
  integer(int64) :: ybase, e

  denom = real(real(MM), real64)
  y1 = iseed
  open(unit=41, file='rng.data', status='old', action='read', iostat=ios)
  if (ios == 0) then
    read(41,*) word
    read(41,*) np
    read(41,*) y1
    read(41,*) rep
    read(41,*) blen
    close(41)
    select case (trim(adjustl(word)))
    case ('serial'); arm = ARM_SERIAL
    case ('serialb'); arm = ARM_SERIALB
    case ('leap');   arm = ARM_LEAP
    case ('block');  arm = ARM_BLOCK
    case ('mrg');    arm = ARM_MRG
    case default; write(6,*) 'rng.data: unknown arm ', trim(word); stop 1
    end select
    armname = trim(adjustl(word))
  end if
  if (np < 1) stop 'rng.data: P must be >= 1'
  ! Replicate segments are always P*L long (P as read), so that the
  ! single-stream references use the same disjoint segments as the
  ! parallel arms.  'serial': one stream, one slab (original seeding);
  ! 'serialb': one stream, but P slabs for the balanced seeding.
  npseg = np
  if (arm == ARM_SERIAL) np = 1
  allocate(st(np), cnt(np)); cnt = 0

  if (arm /= ARM_MRG) then
    if (y1 < 1 .or. y1 > MM-1) stop 'rng.data: y1 must be in [1, m-1]'
    if (rep > 0 .and. blen <= 0) stop 'rng.data: L > 0 needed for replicates'
    if (arm == ARM_BLOCK .and. blen <= 0) stop 'rng.data: block arm needs L > 0'
    if (int(rep+1,int64)*int(npseg,int64)*blen > MM-1) &
         stop 'rng.data: (k+1)*P*L exceeds the MLCG period'
    ybase = modulo(powmod(AA, int(rep,int64)*int(npseg,int64)*blen) * y1, MM)
    if (arm == ARM_LEAP) then
      mult = powmod(AA, int(np, int64))
    else
      mult = AA
    end if
    do r = 0, np-1
      if (arm == ARM_LEAP) then
        e = int(r, int64)
      else
        e = int(r, int64) * blen
      end if
      st(r+1) = modulo(powmod(AA, e) * ybase, MM)
    end do
  else
    call prng_init(PRNG_MRG, nproc=np, stream_offset=rep*np)
  end if
  nvp = np; iown = 1
  ndiv = 0; nmig = 0
end subroutine randmze

real(8) function randmlc(iseed)
  use rng_emul_state
  use prng_streams, only: prng_u01
  implicit none
  integer(int64), intent(inout) :: iseed
  integer :: iown, nvp
  common /vproc/ iown, nvp
  integer(int64) :: icrng
  common /list9/ icrng
  integer :: k
  k = iown
  if (arm == ARM_SERIALB) k = 1
  if (k < 1 .or. k > np) then
    write(6,*) 'randmlc: bad virtual processor ', k; stop 1
  end if
  cnt(k) = cnt(k) + 1
  ! u = x/m evaluated in DOUBLE precision.  (The original randmlc.f
  ! computed seed2/REAL(m) in single precision, which keeps only 24 bits
  ! and rounds x/m to exactly 1.0 for the 64 largest states.)  In double
  ! precision u = x/m is exact to 53 bits and lies in [1/m, 1 - 1/m], so
  ! 0 < u < 1 always.  MRG32k3a returns its native double output.
  if (arm == ARM_MRG) then
    randmlc = prng_u01(k)
  else
    st(k) = modulo(mult * st(k), MM)
    randmlc = real(st(k), real64) / real(MM, real64)
  end if
  if (randmlc <= 0.0_real64 .or. randmlc >= 1.0_real64) nones = nones + 1   ! never expected
  icrng = icrng + 1
end function randmlc

! Rank summary: prints draws per virtual processor and appends one line
! to run_summary.dat:
!   arm rep P nx ny nz iter days confluence maxdraw mindraw totdraw R
!   overrun cpu div(1:6) mig(1:6)
subroutine emul_summary(iter, days, cover, gx, gy, gz, cpu)
  use rng_emul_state
  implicit none
  integer, intent(in) :: iter, gx, gy, gz
  real, intent(in) :: days, cover
  double precision, intent(in) :: cpu
  integer(int64) :: ndiv(6), nmig(6), dmax, dmin, dsum
  common /dircnt/ ndiv, nmig
  logical :: overrun
  dmax = maxval(cnt); dmin = minval(cnt); dsum = sum(cnt)
  overrun = .false.
  if (arm == ARM_BLOCK) overrun = (dmax > blen)
  write(6,'(a,a,a,i0,a,i0)') ' RNG arm = ', trim(armname), ', replicate = ', rep, ', P = ', np
  write(6,'(a,i0,a,i0,a,i0)') ' Draws per virtual processor: min = ', dmin, ', max = ', dmax, &
       ', total = ', dsum
  write(6,'(a,f8.3)') ' R = total draws / sites = ', real(dsum,real64)/(real(gx,real64)*gy*gz)
  write(6,'(a,i0)') ' Uniforms outside (0,1) (must be 0): ', nones
  if (arm == ARM_BLOCK) then
    write(6,'(a,i0,a,f6.3)') ' Block length L = ', blen, ', max/L = ', real(dmax)/real(blen)
    if (overrun) write(6,*) '*** WARNING: a processor overran its block (streams overlap). Increase L. ***'
  end if
  open(unit=42, file='run_summary.dat', status='unknown', position='append')
  write(42,'(a,1x,i0,1x,i0,3(1x,i0),1x,i0,1x,f10.4,1x,f10.7,3(1x,i0),1x,f9.4,1x,l1,1x,f10.2,12(1x,i0))') &
       trim(armname), rep, np, gx, gy, gz, iter, days, cover, dmax, dmin, dsum, &
       real(dsum,real64)/(real(gx,real64)*gy*gz), overrun, cpu, ndiv, nmig
  close(42)
end subroutine emul_summary
