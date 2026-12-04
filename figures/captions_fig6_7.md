## Replacement captions (as specified)

Figure 6. Parallel generation of random numbers using leaping for P = 4 processors. Processor i is
initialized with state y_i and advances its state using the leap multiplier A = a^P mod m before returning
its first pseudorandom number. Dashed boxes in the processor rows denote initialized states, which are not
returned. Solid boxes denote states corresponding to returned pseudorandom numbers. All state transitions
are performed modulo m.

Figure 7. Parallel generation of random numbers using block splitting for P = 4 processors with a block
length of L = 4, shown for illustration. Each processor advances its initialized state using the original
multiplier a before returning its first pseudorandom number. Dashed boxes denote initialized states, which
are not returned. Solid boxes denote the L states corresponding to returned pseudorandom numbers in each
block. All state transitions are performed modulo m.

