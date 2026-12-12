/* ContainerLite — runtime core (Linux-only).
 *
 * Phase-1 draft promises: process isolation with kernel namespaces,
 * resource caps with cgroups v2 + setrlimit(2), fork/exec of the image
 * entrypoint, and a waitpid reaper that feeds metrics back to Oracle.
 *
 * Build:  cc -Wall -O2 -o clite-runtime src/main.c        (see ../Makefile)
 * Usage:  clite-runtime <container-name> <entrypoint> [args...]
 */
#define _GNU_SOURCE
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

/* TODO(PBL step 1 — namespaces):
 *   unshare(CLONE_NEWPID | CLONE_NEWNS | CLONE_NEWIPC | CLONE_NEWUTS
 *           | CLONE_NEWNET);           — EPERM without CAP_SYS_ADMIN
 *   then fork(): the child's getpid() == 1 inside the new PID namespace.
 */

/* TODO(PBL step 2 — resource caps):
 *   setrlimit(RLIMIT_NOFILE, &rl{ .rlim_cur = nofile, .rlim_max = nofile });
 *   mkdir("/sys/fs/cgroup/clite/<name>"); write memory.max, cpu.max,
 *   pids.max; move pid via  echo <pid> > cgroup.procs .
 */

/* TODO(PBL step 3 — supervision):
 *   while (waitpid(pid, &status, 0) > 0) { sample metrics; log to Oracle
 *   via the Python bridge; restart per policy; if WIFSIGNALED && SIGKILL
 *   from OOM, record event_type='OOM'. }
 */

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s <container-name> <entrypoint> [args...]\n",
                argv[0]);
        return 2;
    }
    const char *name = argv[1];
    char **child_argv = &argv[2];

    /* Minimal placeholder until the TODOs land: plain fork+exec. */
    pid_t pid = fork();
    if (pid < 0) { perror("fork"); return 1; }
    if (pid == 0) {
        sethostname(name, strnlen(name, 64));  /* UTS stand-in, needs cap */
        execvp(child_argv[0], child_argv);
        perror("execvp"); _exit(127);
    }

    int status = 0;
    waitpid(pid, &status, 0);
    if (WIFEXITED(status))
        printf("[%s] exited code=%d\n", name, WEXITSTATUS(status));
    else if (WIFSIGNALED(status))
        printf("[%s] killed by signal %d\n", name, WTERMSIG(status));
    return 0;
}
