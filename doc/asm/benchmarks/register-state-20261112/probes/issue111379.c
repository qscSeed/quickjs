void f(void) {
 register long r asm("x28")=238;
 asm volatile("" : "+r"(r));
}
