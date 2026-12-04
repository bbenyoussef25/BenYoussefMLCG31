c
c     This subroutine initially seeds a number of cells (=ncells) in a
c     random fashion (ie, sparsely) in the 3D cellular space and assigns 
c     each cell a random state consisting of a direction index, a 
c     persistence counter, and a phase change counter.
c
      subroutine spr3d(x,y,out,incr,npx,npy,npz,part,dt,istart)
c
      implicit none
      integer*4 i,ix,iy,iz
      integer*4 j,part,idir,idirset,igroset,gronum
      integer*4 nwait0,nwait,istart
      integer*4 npx,npy,npz,ncells
      integer*4 iown,nvp,ir,nmy,nbase,nrem,nsl,iz0
      integer*4 x(npx,npy,npz),y(npx,npy,npz)
      integer*1 out(npx,npy,npz)
      integer*8 iseed
      real*4    dt
      real*8    incr(part+1),randmlc,groran
      logical   motion,mask,movie
c
      common /list1/ ncells,nwait0,nwait
      common /list2/ motion,mask,movie
      common /list13/ iseed
      common /vproc/ iown,nvp
c
c     Balanced seeding (emulates the slab-parallel code): the ncells
c     seed cells are divided among the nvp slabs; slab ir (1..nvp)
c     receives nbase = ncells/nvp cells, and the last nrem = mod(ncells,
c     nvp) slabs one more.  Each slab places its cells uniformly at
c     random within its own planes, using its own stream (iown = ir).
c     With nvp = 1 this is identical to the original serial seeding.
c
      nsl=npz/nvp
      nbase=ncells/nvp
      nrem=mod(ncells,nvp)
      do 40 ir=1,nvp
      iown=ir
      iz0=(ir-1)*nsl
      nmy=nbase
      if (ir.gt.nvp-nrem) nmy=nbase+1
      do 30 i=1,nmy
         ix=int(randmlc(iseed)*npx+1)
         iy=int(randmlc(iseed)*npy+1)
         iz=iz0+int(randmlc(iseed)*nsl+1)
         do while (x(ix,iy,iz) .ne. 0) 
            ix=int(randmlc(iseed)*npx+1)
            iy=int(randmlc(iseed)*npy+1)
            iz=iz0+int(randmlc(iseed)*nsl+1)
         end do
         idir=int(randmlc(iseed)*7)
         if (idir.eq.0) then
            idirset=nwait0*10000
         else
            idirset=idir*1000000+nwait*10000
         end if
         groran=randmlc(iseed)
         do 22 j=1,part
            if(groran.ge.incr(j).and.groran.lt.incr(j+1))then
               gronum=j
               goto 24
            end if
 22      continue
 24      igroset=istart/dt-1+gronum+10
         x(ix,iy,iz)=idirset+igroset
         y(ix,iy,iz)=x(ix,iy,iz)
         if (movie) out(ix,iy,iz)=1
 30   continue
 40   continue
      iown=1
c     
      return
      end


