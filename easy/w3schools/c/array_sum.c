/* Topic: https://www.w3schools.com/c/c_arrays_loop.php */
#include <assert.h>
#include <stdio.h>

int array_sum(const int numbers[], int length) {
  int sum = 0;
  for (int i = 0; i < length; i++) {
    sum += numbers[i];
  }
  return sum;
}

int main(void) {
  int myNumbers[] = {25, 50, 75, 100};
  assert(array_sum(myNumbers, 4) == 250);
  assert(array_sum(myNumbers, 0) == 0);
  printf("ok\n");
  return 0;
}
