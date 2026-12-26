/*
 * 7 Days Salvation (Hebdomad: Seven Vigils - Modern SDL3 Engine)
 * Native Linux x86_64 Standalone Executable Launcher
 */

#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include <libgen.h>
#include <limits.h>

int main(int argc, char *argv[]) {
    char exe_path[PATH_MAX];
    ssize_t len = readlink("/proc/self/exe", exe_path, sizeof(exe_path) - 1);
    if (len == -1) {
        perror("readlink /proc/self/exe");
        return 1;
    }
    exe_path[len] = '\0';

    char *dir = dirname(exe_path);
    if (chdir(dir) != 0) {
        perror("chdir");
        return 1;
    }

    // Force X11/EGL to prevent Wayland EGL crash, and default DISPLAY if unset
    unsetenv("WAYLAND_DISPLAY");
    setenv("EGL_PLATFORM", "x11", 1);
    setenv("SDL_VIDEO_DRIVER", "x11", 1);
    if (!getenv("DISPLAY")) {
        setenv("DISPLAY", ":1", 0);
    }

    char script_path[PATH_MAX];
    snprintf(script_path, sizeof(script_path), "%s/play_2nd_build.sh", dir);

    // Build argument list
    char **new_argv = malloc((argc + 2) * sizeof(char *));
    if (!new_argv) {
        perror("malloc");
        return 1;
    }

    new_argv[0] = script_path;
    for (int i = 1; i < argc; i++) {
        new_argv[i] = argv[i];
    }
    new_argv[argc] = NULL;

    execv(script_path, new_argv);

    perror("execv play_2nd_build.sh");
    free(new_argv);
    return 1;
}
