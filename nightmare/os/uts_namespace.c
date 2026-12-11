/*
 * Demonstrates creating a child process in a new UTS namespace and setting
 * the child's hostname, then waiting for the child to terminate.
 */
#define _GNU_SOURCE

#include <errno.h>
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>

/* Allocate one mebibyte of memory for the child process stack. */
#define STACK_SIZE (1024 * 1024)

/*
 * The entry point for the cloned process.
 * arg is the new hostname supplied on the command line.
 */
static int childFunc(void *arg)
{
    const char *hostname = (const char *)arg;

    if (sethostname(hostname, strlen(hostname)) == -1) {
        fprintf(stderr, "sethostname failed: %s\n", strerror(errno));
        return EXIT_FAILURE;
    }

    printf("Child hostname set to: %s\n", hostname);
    return EXIT_SUCCESS;
}

int main(int argc, char *argv[])
{
    char *stack;
    char *stackTop;
    pid_t pid;

    if (argc != 2) {
        fprintf(stderr, "Usage: %s <child-hostname>\n", argv[0]);
        return EXIT_FAILURE;
    }

    /* clone() requires a pointer to the top of the stack. */
    stack = mmap(NULL, STACK_SIZE, PROT_READ | PROT_WRITE,
                 MAP_PRIVATE | MAP_ANONYMOUS | MAP_STACK, -1, 0);
    if (stack == MAP_FAILED) {
        fprintf(stderr, "mmap failed: %s\n", strerror(errno));
        return EXIT_FAILURE;
    }
    stackTop = stack + STACK_SIZE;

    /*
     * Create a child in a new UTS namespace. CLONE_NEWUTS isolates hostnames
     * and domain names, while SIGCHLD records that this is a child process.
     */
    pid = clone(childFunc, stackTop, CLONE_NEWUTS | SIGCHLD, argv[1]);
    if (pid == -1) {
        fprintf(stderr, "clone failed: %s\n", strerror(errno));
        munmap(stack, STACK_SIZE);
        return EXIT_FAILURE;
    }

    if (waitpid(pid, NULL, 0) == -1) {
        fprintf(stderr, "waitpid failed: %s\n", strerror(errno));
        munmap(stack, STACK_SIZE);
        return EXIT_FAILURE;
    }

    printf("Child has terminated\n");
    munmap(stack, STACK_SIZE);
    return EXIT_SUCCESS;
}