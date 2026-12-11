/* Topic: https://www.w3schools.com/c/c_arrays.php */
#include <assert.h>
#include <stdio.h>

int find_max(const int numbers[], int length) {
  int max = numbers[0];
  for (int i = 1; i < length; i++) {
    if (numbers[i] > max) {
      max = numbers[i];
    }
  }
  return max;
}

int main(void) {
  int values[] = {12, 45, 7, 89, 23};
  int negatives[] = {-5, -2, -9};
  assert(find_max(values, 5) == 89);
  assert(find_max(negatives, 3) == -2);
  printf("ok\n");
  return 0;
}
