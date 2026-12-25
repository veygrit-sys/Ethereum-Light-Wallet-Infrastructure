// Caller validates and copies the bounded Uint32 input before entering Wasm.
unsigned reserve(unsigned *units, unsigned char *flags, unsigned count, unsigned left) {
  for (unsigned i=0;i<count;i++){
    unsigned u=units[i];
    flags[i]=u<=left;
    if(u<=left)left-=u;
  }
  return left;
}
