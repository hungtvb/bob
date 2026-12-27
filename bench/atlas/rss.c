// Linux: launch Bob from a small process so Python's pre-exec RSS does not
// impose a high floor on the child's ru_maxrss.
#define _GNU_SOURCE
#include <errno.h>
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    pid_t child = fork();
    if (child < 0) return 3;
    if (!child) {
        execv(argv[1], argv + 1);
        perror("execv");
        _exit(127);
    }
    int status;
    struct rusage usage;
    while (wait4(child, &status, 0, &usage) < 0)
        if (errno != EINTR) return 4;
    if (!WIFEXITED(status)) return 5;
    if (WEXITSTATUS(status)) return WEXITSTATUS(status);
    fprintf(stderr, "peak_kib=%ld\n", usage.ru_maxrss);
    return 0;
}
