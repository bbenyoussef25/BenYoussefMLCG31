! Runs the leap arm of rng_arms.f90 for one rank, without MPI.
!   ./drv RANK P      (no rng.data present: leap, y1 = 123, replicate 0)
program drv
  use, intrinsic :: iso_fortran_env, only: int64
  implicit none
  integer :: myid, nprocs, root, mypred, mysucc, j
  integer(int64) :: iseed, icrng, ndiv(6), nmig(6)
  real(8) :: randmlc, u
  character(8) :: arg
  common /mpistuff/ myid, nprocs, root, mypred, mysucc
  common /list9/ icrng
  common /dircnt/ ndiv, nmig
  call get_command_argument(1, arg); read(arg, *) myid
  call get_command_argument(2, arg); read(arg, *) nprocs
  iseed = 123
  call randmze(iseed)
  write(*, '(a,i3,a,i12)') 'rank', myid, ' start state', iseed
  do j = 1, 4
    u = randmlc(iseed)
    write(*, '(i12,f22.17)') iseed, u
  end do
end program
