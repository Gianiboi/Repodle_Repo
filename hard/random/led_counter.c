#include <signal.h>
#include <stdio.h>
#include <unistd.h>

int pins[4] = { 17, 27, 22, 23 };
volatile int running = 1;

void stop(int sig)
{
    running = 0;
}

void write_file(const char *path, const char *text)
{
    FILE *f = fopen(path, "w");
    if (f == NULL) {
        perror(path);
        return;
    }
    fprintf(f, "%s", text);
    fclose(f);
}

void set_led(int i, int on)
{
    char path[64];
    snprintf(path, sizeof path, "/sys/class/gpio/gpio%d/value", pins[i]);
    write_file(path, on ? "1" : "0");
}

int main(void)
{
    char path[64], number[16];

    signal(SIGINT, stop);

    for (int i = 0; i < 4; i++) {
        snprintf(number, sizeof number, "%d", pins[i]);
        write_file("/sys/class/gpio/export", number);
    }
    usleep(200000);
    for (int i = 0; i < 4; i++) {
        snprintf(path, sizeof path, "/sys/class/gpio/gpio%d/direction", pins[i]);
        write_file(path, "out");
    }

    int count = 0;
    while (running) {
        for (int i = 0; i < 4; i++)
            set_led(i, (count >> i) & 1);
        printf("%2d = %d%d%d%d\n", count, (count >> 3) & 1, (count >> 2) & 1, (count >> 1) & 1, count & 1);
        sleep(1);
        count = (count + 1) % 16;
    }

    for (int i = 0; i < 4; i++) {
        set_led(i, 0);
        snprintf(number, sizeof number, "%d", pins[i]);
        write_file("/sys/class/gpio/unexport", number);
    }
    printf("\nLEDs off.\n");
    return 0;
}
