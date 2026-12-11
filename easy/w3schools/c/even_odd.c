/* Topic: https://www.w3schools.com/c/c_operators.php (modulus) */
#include <assert.h>
#include <stdio.h>

int is_even(int number) {
  return number % 2 == 0;
}

int main(void) {
  assert(is_even(4));
  assert(!is_even(7));
  assert(is_even(0));
  assert(!is_even(-3));
  printf("ok\n");
  return 0;
}
