c     
c     This is the main program that simulates cell proliferation and 
c     migration using a 3-dimensional model of cellular automata: each
c     cell occupies one cubic site. This is the serial code in Fortran77.
c     (It accommodates a 7-digit state):
c
      program main3d
c
      implicit  none
      integer*4 part,istart,iend,nstep
      integer*4 npx,npy,npz,ntot
      integer*4 cell_size
      real*4    dt, day_fac, dt_min

*     Input Parameters:

      parameter (dt=1.0/5.0,istart=12,iend=30)
c      parameter (part=Int(iend/dt-istart/dt))
      parameter (part=iend/dt-istart/dt)
c
c     part will change if any or all of: dt, istart, & iend were
c     modified.
*     The values of the three dimensions of the cellular array:
c
      include 'size.inc'
*     The total number of computational sites:
      parameter (ntot=npx*npy*npz)
*     The maximum number of simulation steps & cell size (in microns):
      parameter (nstep=3, cell_size = 10)

*     Other Variables:

      integer*2 i_flag
      integer*4 cx,cy,rad,st_height,end_height
      integer*4 nwait0,nwait
      integer*4 x(npx,npy,npz),y(npx,npy,npz)
      integer*1 out(npx,npy,npz),out2(npx,npy)
      integer*4 i,j,xx(ntot),yy(ntot),zz(ntot)
      integer*4 k,l,mostep,fac,iter,final
      integer*4 pt_mark(npx),rowmat(npy),colmat(npx),xymat(npz)
      integer*4 cir,height,ranged,nph
      integer*4 num,ncells,count,mntot
      integer*4 num_coll
      integer*4 start(8),ctime(8),cell_count
      integer*8 iseed,elapsed,icrng
c
      real*4    his1,his2,his3,conf,d_ay
      real*4    max_speed, avgcoll
      real*4    prog_start, prog_finish, tarray(2), etime
c
      real*8    incr(part+1),cover,wgro(part)
      real*8    aw7,awg(6),awg7,pix,avgpix
      logical   motion,mask,movie,full
      character*1 onedim,TAB
      character*2 twodim
      character*4 datfile,surface
      character*6 shape
      character*7 RUNID
      character*10 filcov,avgspd,frame,prolif,collavg
      character*11 HISTORY,OUTFILE
c
*     COMMON Data Blocks:
c
      common /list1/ ncells,nwait0,nwait
      common /list2/ motion,mask,movie
      common /list3/ shape,surface,filcov,avgspd,frame
      common /list4/ cir
      common /list5/ height
      common /list6/ ranged
      common /list7/ his1,his2,his3,conf
      common /list8/ fac
      common /list9/ icrng
      common /list10/ aw7
      common /list11/ awg7
      common /list12/ st_height,end_height
      common /list13/ iseed
      common /list14/ onedim,twodim
      common /list15/ awg
      common /list16/ num_coll
      integer*4 iown,nvp
      common /vproc/ iown,nvp
c
c     Do some initializations:
c
c      call date_and_time(values=start)
      prog_start = etime(tarray)

      write(6,*) 'part is ', part

c
      day_fac = 24/dt
      dt_min = dt * 60.0
      TAB=' '
      collavg = 'ycollide'
      prolif='proliferec'
      write(6,804) npx,npy,npz
 804  FORMAT(' ','Starting the sequential simulation with a ',I4,' by',
     1     I4,' by',I4,' 3D cellular array.',/)
c
c     Read program parameters from file "cell3d.data".
c
      open(unit=15,FILE='cell3d.data',STATUS='OLD')
      read(15,805) RUNID
 805  format(A7)
      read(15,*) conf
      read(15,*) mask
      read(15,806) shape
 806  format(A6)
      read(15,*) cir
      read(15,*) st_height
      read(15,*) end_height
      read(15,*) ncells
      read(15,*) nwait
      read(15,*) nwait0
      read(15,*) fac
      read(15,*) his1
      read(15,*) his2
      read(15,*) his3
      read(15,*) awg7
      read(15,*) aw7
      read(15,*) awg(1)
      read(15,*) awg(2)
      read(15,*) awg(3)
      read(15,*) awg(4)
      read(15,*) awg(5)
      read(15,*) awg(6)
      read(15,*) motion
      read(15,*) movie
      read(15,807) surface
 807  format(A4)
      read(15,808) onedim
 808  format(A1)
      read(15,809) twodim
 809  format(A2)
      rewind 15
c
c     Initialize the 2 copies of the cellular array to zero (empty):
c     x(,,) is used as a scratch array, y(,,) is obtained from previous 
c     simulation step.
c
      do 15 k=1,npz
         do 10 j=1,npy
            do 5 i=1,npx
               x(i,j,k)=0
               y(i,j,k)=0
 5          continue
 10      continue
 15   continue
c
c     If movie is true, initialize the array out & out2 to zero, also.
c
      if (movie) then
         do k=1,npz
            do j=1,npy
               do i=1,npx
                  out(i,j,k)=0
               end do
            end do
         end do
         do j=1,npy
            do i=1,npx
               out2(i,j)=0
            end do
         end do
      end if
c
c     If part of the cellular domain is masked (eg: in case of growth and 
c     motion within a cylinder.), then perform the neccessary masking
c     of the sites of the array.
c
      if (mask) then
         cx=(npx+1)/2
         cy=(npy+1)/2
         rad=(npy-1)/2
         do 8 k=1,npz
            do 7 j=1,npy
               do 6 i=1,npx
                  if (((i-cx)**2+(j-cy)**2).ge.rad**2) then
                     x(i,j,k)=9999
                     y(i,j,k)=9999
                  end if
 6             continue
 7          continue
 8       continue
      end if
c
      if(motion) then
         max_speed = ((1.0/dt) * real(cell_size))/real(fac)
      else
         max_speed = 0.0
      endif

c      max_speed = ((1.0/dt) * real(cell_size))/real(fac)
c     
c     Distribute the division times of mammalian (endothelial) cells over
c     the array: wgro.
c
      nph=part/3
      do i=1,nph
         wgro(i)=his1/nph
      end do
      do i=nph+1,2*nph
         wgro(i)=his2/nph
      end do
      do i=(2*nph)+1,part
         wgro(i)=his3/nph
      end do
c
c     Then, obtain and implement a discrete probability distribution
c     function of the above division times, that is given by:
c     incr(1:part+1).
c
      incr(1)=0.0
      do i=2,part
         incr(i)=incr(i-1)+wgro(i-1)
      end do
      incr(part+1)=1.0
c
c     Start the timing of this program by calling the following procedure: 
c
c      call date_and_time(values=start)
c
c     Start the pseudorandom number generator.
c
      call randmze(iseed)

c     Depending on the shape of initial seeding density of cells, call
c     the corresponding subroutine to implement this initial seeding.
c     (note: 'cylder' mean cylindrical seeding, 'sparse' means random
c     uniform seeding, 'stripe' means a substrate seeding, 'single': a
c     single cell, and the last is an empty cylinder surrounded by cells.)
c
      if (shape.eq.'cylder') then  
         call crl3d(x,y,out,incr,npx,npy,npz,part,dt,istart)    
      else if (shape.eq.'sparse') then
         call spr3d(x,y,out,incr,npx,npy,npz,part,dt,istart)
      else if (shape.eq.'stripe') then
         call stp3d(x,y,out,incr,npx,npy,npz,part,dt,istart)
      else if (shape.eq.'single') then
         call sgl3d(x,y,out,incr,npx,npy,npz,part,dt,istart)
      else if (shape .eq. 'empcyl') then
         call ecl3d(x,y,out,incr,npx,npy,npz,part,dt,istart)
      end if                                                                
c
c     If movie is true, then output file names in file "frame". These
c     names are then read later and used to identify files holding output
c     data (a 2D slice of the 3D cellular array) after each simulation 
c     step.
c
      if (movie) then
         open(unit=2,file=frame,status='NEW')
         do 190 i=1,(nstep*npz)+1
            i_flag=int(alog10(float(i))+1)
            goto (191,193,195,197),i_flag
 191        write(2,192) i
 192        format('000',i1)
            goto 190
 193        write(2,194) i
 194        format('00',i2)
            goto 190
 195        write(2,196) i
 196        format('0',i3)
            goto 190
 197        write(2,198) i
 198        format(i4)
 190     continue
         endfile 2
         rewind 2
c
c     Output the initial state of the cellular array, slice by slice, 
c     and its dimensions (if needed).
c
         do k=1,npz
            read(2,160) datfile
 160        format(a4)
            open(unit=7,file=datfile,status='new')
            do j=1,npy
               do i=1,npx
                  out2(i,j)=out(i,j,k)
c                 write(7,*) i,j,k,out(i,j,k)
               end do
            end do
            do i=1,npx
               write(7,28) (out2(i,j),j=1,npy)
 28            format(256I4)
            end do
            close(unit=7)
         end do
      end if

c      goto 8888

c
c     In case of masking or not masking, we need to compute the total 
c     number of sites in the cellular array that are not masked (ie,
c     total number of available computational sites).  This is
c     for the purpose of being able to compute the coverage percentage,
c     and other simulation parameters.
c
      if (mask) then
         mntot=0
         do 37 k=1,npz
            do 35 j=1,npy
               do 33 i=1,npx
                  if (x(i,j,k).ne.9999) mntot=mntot+1
 33            continue
 35         continue
 37      continue
         cover=float(ncells)/float(mntot)
      else
         mntot=ntot
         cover=float(ncells)/float(ntot)
      end if
c
*     Before simulation starts, we have:
c
      iter=0
      full=.false.
c
*     We open the file containing the coverage percentages, and output the
*     initial coverage value (yc03slow):
c
      open(unit=16,file=filcov,status='new')
      write(16,100) 0.0, cover
c
c     The following file contains the number of cells at each 
c     iteration (proliferec)= proliferation record:
c
      open(unit=11,file=prolif,status='new')
      write(11,130) 0.0, ncells
c
c     Output some info. about this simulation run by forming the names 
c     of two output files: 'RUNID.hst' which stores the values
c     of all input parameters; & 'RUNID.out' that stores all outputs 
c     (iteration, number of cells, surface coverage, and average speed) 
c     in one file.
c
      HISTORY = RUNID//'.hst'
      OUTFILE = RUNID//'.out'
*
      open(unit=17,file=HISTORY,status='new')
      open(unit=27,file=OUTFILE,status='new')
c
c     Now, write the input data into the history file.
c
      write(17,901) RUNID(1:7),npx,npy,npz,conf,mask,shape,ncells,
     1 nwait,nwait0,fac,his1,his2,his3,awg7,aw7,awg(1),awg(2),awg(3),
     2 awg(4),awg(5),awg(6),motion,movie,surface,onedim,twodim,mntot

 901  format(//' *** Sequential Simulation of the 3D Proliferation and', 
     1     1X,'and Migration of Mammalian Cells ***',//,
     1 ' *** RUNID : ',A7,'  ***',//,
     1 'X Dimension                                = ',I5,/,
     1 'Y Dimension                                = ',I5,/,
     2 'Z dimension                                = ',I5,/,
     2 'Percent required to reach confluence       = ',G12.6,/,
     2 'Mask (true/false)                          = ',L5,/,
     2 'Shape of initial seed distribution         = ',A6,/,
     3 'Number of cells                            = ',I9,/,
     3 'Nwait                                      = ',I5,/,
     3 'Nwait0                                     = ',I5,/,
     3 'Speed factor                               = ',I5,/,
     4 '% of cells having division b/w 12 & 18 hrs = ',G12.6,/,
     4 '% of cells having division b/w 18 & 24 hrs = ',G12.6,/,
     4 '% of cells having division b/w 24 & 30 hrs = ',G12.6,/,
     4 'Average weight factor (growth)             = ',G12.6,/,
     5 'Average weight factor (motion)             = ',G12.6,/,
     5 'Growth probability to a free eastern site  = ',G12.6,/,
     5 'Growth probability to a free northern site = ',G12.6,/,
     5 'Growth probability to a free western site  = ',G12.6,/,
     6 'Growth probability to a free southern site = ',G12.6,/,
     6 'Growth probability to a free site above    = ',G12.6,/,
     6 'Growth probability to a free site below    = ',G12.6,/,
     6 'Motion (true/false)                        = ',L5,/,
     7 'Movie (true/false)                         = ',L5,/,
     7 'Surface of simulation                      = ',A4,/,
     7 'Which 1 dimension has periodic connections = ',A1,/,
     7 'Which 2 dims. have periodic boundaries     = ',A2,/,
     8 'Total number of computational sites        = ',I10)
c
c     If motion of cells is simulated, we compute the average speed of 
c     locomotion at the end of each step and is then written in file 
c     "avgspd" (ys03slow). Likewise for average number of collisions
c     (ycollide):
c 
      if (motion) open(unit=10,file=avgspd,status='new')
      if (motion) open(unit=12,file=collavg,status='new')
c
c     Output data in one file, OUTFILE, formatted for KaleidaGraph or
c     any other graphing/plotting software:
c     
      write(27,943) TAB,TAB,RUNID,TAB,RUNID,TAB,RUNID
 943  format('Iteration',A1,'Days',A1,'Cells--',A7,A1,'Confl--',A7,A1,
     1     'Speed--',A7)
c
c     ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
c     This Is The MAIN Do-While Loop For The Simulation Of Cell Growth 
c     And Motion: Let The Simulation Run!
c     ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
c
      open(unit=22,file='growth.dat',status='unknown')
      write(22,'(a)') '# iter days cells confluence'
      write(22,'(i7,1x,f10.4,1x,i10,1x,f10.7)') 0, 0.0, ncells, cover
c
      do while (.not. full)
c      
*     Increment the iteration count; mostep is used to determine whether
*     the current iteration is a motion step, then compute the corresponding
*     number of days since the simulation started.
c
         iter=iter+1
         mostep=mod(iter,fac)
         d_ay=iter/day_fac

c         write(6,*) mostep
c         goto 9999
c
c     At the beginning of each simulation step, out( , , ) array is set 
c     to zero, if movie is true.
c
         if (movie) then
            do 47 l=1,npz
               do 45 k=1,npy
                  do 43 j=1,npx
                     out(j,k,l)=0
 43               continue
 45            continue
 47         continue
         end if
c
c     The rows, columns, & (x,y) surfaces are randomly ordered 
c     (or scrambled!).
c
c        (serial emulation: global operations use virtual processor 1)
         iown = 1
         call scramble3d(pt_mark,rowmat,colmat,xymat,npx,npy,npz)
c
c     If motion is also simulated, then see if cells can move in this step
c     (this depends on the speed factor used = fac, and thus the value of 
c     mostep). If they cannot move, then call stay3d to update their state.
c     From their state and depending on the simulated surface, call the 
c     appropriate growth routine (when count > 0).
c
         if (motion) then
            if (mostep.ne.0) then
               call stay3d(x,y,colmat,rowmat,xymat,npx,npy,npz,xx,yy,         
     1              zz,ntot,count)
               if (surface.eq.'flat') then
                  do 69 j=1,count
                     call growft3d(x,xx(j),yy(j),zz(j),incr,npx,npy,       
     1                    npz,part,dt,istart)
 69               continue
               else if (surface.eq.'tori') then
                  do 60 j=1,count
                     call growtr3d(x,xx(j),yy(j),zz(j),incr,npx,npy,
     1                    npz,part,dt,istart)
 60               continue
               else if (surface.eq.'p_2D') then
                  do 57 j=1,count
                     call growtd3d(x,xx(j),yy(j),zz(j),incr,npx,npy,
     1                    npz,part,dt,istart)
 57               continue
               else
                  do 55 j=1,count
                     call growtu3d(x,xx(j),yy(j),zz(j),incr,npx,npy,
     1                    npz,part,dt,istart)
 55               continue
               end if
c             
            else
c
c     If cells can move during this step, then depending on the simulated 
c     surface, we call first the appropriate motion routine, then 
c     the corresponding growth routine, and in between compute the average 
c     speed of locomotion of all cells during this step.
c
               if (surface.eq.'flat') then
                  call moveft3d(x,y,count,xx,yy,zz,npx,npy,npz,ntot,   
     1                 rowmat,colmat,xymat,pix,num)
               else if (surface.eq.'tori') then
                  call movetr3d(x,y,count,xx,yy,zz,npx,npy,npz,ntot,
     1                 rowmat,colmat,xymat,pix,num)
               else if (surface.eq.'p_2D') then
                  call movetd3d(x,y,count,xx,yy,zz,npx,npy,npz,ntot,
     1                 rowmat,colmat,xymat,pix,num)
               else
                  call movetu3d(x,y,count,xx,yy,zz,npx,npy,npz,ntot,
     1                 rowmat,colmat,xymat,pix,num)
               end if
c
               cell_count = 0
               do l=1,npz
                  do k=1,npy
                     do j=1,npx
                        if (x(j,k,l) .ne. 0 .and. x(j,k,l) .ne. 9999) 
     1                       then
                           cell_count = cell_count + 1
                        end if
                     end do
                  end do
               end do
               num = cell_count
c
               avgpix=pix/num
               avgcoll = (num_coll * 60.0)/(real(num) * dt_min)
c
               write(10,88) d_ay, avgpix * max_speed
c               write(10,88) d_ay,avgpix 
               write(12,88) d_ay, avgcoll
 88            format(F10.6,4X,F11.6)
c               write(10,100) iter,d_ay,avgpix
               if (surface.eq.'flat') then
                  do 70 j=1,count
                     call growft3d(x,xx(j),yy(j),zz(j),incr,npx,npy,
     1                    npz,part,dt,istart)
 70               continue
               else if (surface.eq.'tori') then
                  do 72 j=1,count
                     call growtr3d(x,xx(j),yy(j),zz(j),incr,npx,npy,
     1                    npz,part,dt,istart)
 72               continue
               else if (surface.eq.'p_2D') then
                  do 71 j=1,count
                     call growtd3d(x,xx(j),yy(j),zz(j),incr,npx,npy,
     1                    npz,part,dt,istart)
 71               continue
               else
                  do 74 j=1,count
                     call growtu3d(x,xx(j),yy(j),zz(j),incr,npx,npy,
     1                    npz,part,dt,istart)
 74               continue
               end if
            end if
c
c     If motion of cells is not simulated, call stay3d to update the state 
c     of every cell that is not ready for division (ie, growth). Then, 
c     depending on the simulated surface, call the appropriate growth 
c     routine (when count > 0).
c     
         else
            call stay3d(x,y,colmat,rowmat,xymat,npx,npy,npz,xx,yy,
     1           zz,ntot,count)
            if (surface.eq.'flat') then
               do 300 j=1,count
                  call growft3d(x,xx(j),yy(j),zz(j),incr,npx,npy,
     1                 npz,part,dt,istart)
 300           continue
            else if (surface.eq.'tori') then
               do 310 j=1,count
                  call growtr3d(x,xx(j),yy(j),zz(j),incr,npx,npy,
     1                 npz,part,dt,istart)
 310           continue
            else if (surface.eq.'p_2D') then
               do 315 j=1,count
                  call growtd3d(x,xx(j),yy(j),zz(j),incr,npx,npy,
     1                 npz,part,dt,istart)
 315           continue
            else
               do 320 j=1,count
                  call growtu3d(x,xx(j),yy(j),zz(j),incr,npx,npy,
     1                 npz,part,dt,istart)
 320           continue
             end if
c
         end if
c
c     Save the newly obtained cellular array after simulating one step
c     of cell growth and/or motion.
c
         cell_count = 0
         do l=1,npz
            do k=1,npy
               do j=1,npx
                  if (x(j,k,l) .ne. 0 .and. x(j,k,l) .ne. 9999) then
                     cell_count = cell_count + 1
                  end if
                  y(j,k,l)=0
                  y(j,k,l)=x(j,k,l)
               end do
            end do
         end do
         ncells = cell_count
c   
c     Compute the coverage percentage at the end of this simulation step 
c     both when the mask is true and false.
c
         if (mask) then
            cover=float(ncells)/float(mntot)
         else  
            cover=float(ncells)/float(ntot)
         end if
c 
*     Then, output the above coverage percentage:
c
c     write(16,100) cover, avgpix, avgcoll
         write(16,100) d_ay, cover
         write(22,'(i7,1x,f10.4,1x,i10,1x,f10.7)') iter, d_ay, ncells, 
     >        cover
 100     FORMAT(F10.6,4X,F9.6)
c
         if (mostep .eq. 0) then
            write(6,*) iter, d_ay, cover, avgpix, avgcoll
c     write(6,*) d_ay, ncells, avgpix*max_speed, avgcoll
         end if
c  
c     If movie is true, then set each occupied site to 1 (for display
c     and visualization purposes):
c
         if (movie) then
            do 450 l=1,npz
               do 470 k=1,npy
                  do 490 j=1,npx
                     if (x(j,k,l).ne.0.and.x(j,k,l).ne.9999) then
                        out(j,k,l)=1
                     end if
 490              continue
 470           continue
 450        continue
c     
c     When motion/proliferation are (is) simulated and movie is true, 
c     then output the current 3D cellular array in a format convenient
c     for use by the 3D visualization software (each 2D slice is 
c     written into a separate file):
c
            if (d_ay .ge. 6.0) then
               do l=1,npz
                  read(2,160) datfile
                  open(unit=8,file=datfile,status='new')
                  do j=1,npy
                     do k=1,npx
                        out2(k,j)=out(k,j,l)
c     write(8,*) k,j,l,out(k,j,l)
                     end do
                  end do
                  do k=1,npx
                     write(8,28) (out2(k,j),j=1,npy)
                  end do
                  close(unit=8)
               end do
               goto 8888
            end if
         end if
c     
c     
c     Output data in OUTFILE and prolif for plotting purposes 
c     (KaleidaGraph):
c
         if (mostep .eq. 0) then
            write(27,944) iter,TAB,TAB,TAB,d_ay,TAB,ncells,TAB,
     1           TAB,TAB,TAB,cover,TAB,TAB,TAB,TAB,TAB,avgpix
         else
            write(27,944) iter,TAB,TAB,TAB,d_ay,TAB,ncells,TAB,
     1           TAB,TAB,TAB,cover,TAB,TAB,TAB,TAB,TAB,0.0
         endif
 944     FORMAT(I5,3(A1),F7.4,A1,I9,4(A1),F9.6,5(A1),F9.6)
c
         write(11,130) d_ay, ncells
c     write(11,100) cover, avgcoll
 130     format(F9.6,4X,I12)
c 
c     If 99% < confluence >= 1.0 is reached, then stop the simulation 
c     and exit the main while loop.
c
         if ((cover .gt. conf) .and. (cover .le. 1.0)) then
            full = .true.
         end if
c
c     
c 9999 continue
c
      end do
*
c      
c     In case of motion, close unit 10 containing average speed of cells
c     and unit 12 containing average number of collisions.
*
      if (motion) close(unit=10)
      if (motion) close(unit=12)
c
c     Even if motion was not simulated during the final step & movie still 
c     true, output the contents of the cellular array at the end of 
c     the simulation:
c
      if (movie) then
         final=mod(iter,fac)
         if (fac .ne. 1 .and. final .ne. 0) then
            do k=1,npz
               read(2,160) datfile
               open(unit=9,file=datfile,status='new')
               do j=1,npy
                  do i=1,npx
                     out2(i,j)=out(i,j,k)
c     write(9,*) i,j,k,out(i,j,k)
                  end do
               end do
               do i=1,npx
                  write(9,28) (out2(i,j),j=1,npy)
               end do
               close(unit=9)
            end do
         end if
      end if
c
c     Close the remaining opened files:
c
      close(unit=11)
      close(unit=16)
      close(unit=17)
      close(unit=27)
c
c     Output the total number of random numbers used:
c
*      write(6,*)
*      write(6,*) 'Total number of random numbers generated is: ', icrng
c
c     Obtain the CPU time of the program (in milliseconds):
c
c     call date_and_time(values=ctime)
      prog_finish = etime(tarray)
      close(unit=22)
      call emul_summary(iter, d_ay, real(cover), npx, npy, npz,
     >     dble(prog_finish - prog_start))
      write(6,*)
      write(6,*)'CPU Time--in seconds--is: ',prog_finish - prog_start
c
c     THE END of the program!
c
 8888 stop
      end
















