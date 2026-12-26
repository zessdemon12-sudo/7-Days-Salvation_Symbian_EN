/* ==============================================================================
 * 7 Days: Salvation - Native Linux Execution Binary (Native Window Mode)
 * ==============================================================================
 * Native ELF executable for PC Linux (x86_64).
 * Strictly contained within /media/a1/game p/7-Days-Salvation_Symbian_EN.
 * No root access required. Zero writes to /home or /root.
 * Features:
 *   - Direct Native Window Execution (Original Unscaled Window)
 *   - English and High-Res Chinese PC version support
 *   - Unprivileged bubblewrap sandbox with in-memory tmpfs
 * ============================================================================== */

#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/stat.h>
#include <sys/types.h>

#define BASE_DIR "/media/a1/game p/7-Days-Salvation_Symbian_EN"

static void print_usage(const char *prog) {
    printf("=================================================================\n");
    printf("         7 Days: Salvation - Native Linux Launcher               \n");
    printf("=================================================================\n");
    printf("Usage: %s [OPTIONS]\n\n", prog);
    printf("Game Version Options:\n");
    printf("  --en         Launch English PC version (208x154) [DEFAULT]\n");
    printf("  --cn         Launch High-Res Chinese PC version (320x240)\n\n");
    printf("Other Options:\n");
    printf("  --help, -h   Show this help message\n");
    printf("=================================================================\n");
}

int main(int argc, char *argv[]) {
    int use_cn = 0;

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--cn") == 0 || strcmp(argv[i], "-cn") == 0) {
            use_cn = 1;
        } else if (strcmp(argv[i], "--en") == 0 || strcmp(argv[i], "-en") == 0) {
            use_cn = 0;
        } else if (strcmp(argv[i], "--help") == 0 || strcmp(argv[i], "-h") == 0) {
            print_usage(argv[0]);
            return 0;
        } else if (strcmp(argv[i], "--window-stretch") == 0 || strcmp(argv[i], "-ws") == 0 ||
                   strcmp(argv[i], "--window") == 0 || strcmp(argv[i], "-w") == 0 ||
                   strcmp(argv[i], "--borderless") == 0 || strcmp(argv[i], "-b") == 0 ||
                   strcmp(argv[i], "--window-fit") == 0 || strcmp(argv[i], "-wf") == 0 ||
                   strcmp(argv[i], "--fit") == 0 || strcmp(argv[i], "--fullscreen") == 0 ||
                   strcmp(argv[i], "-f") == 0 || strcmp(argv[i], "--stretch") == 0 ||
                   strcmp(argv[i], "-s") == 0) {
            printf("[!] Note: Stretched/scaled display modes have been fully deleted.\n");
            printf("    Running in native window mode.\n");
        } else if (strcmp(argv[i], "--original") == 0 || strcmp(argv[i], "-o") == 0) {
            /* Kept for compatibility */
        } else {
            fprintf(stderr, "Unknown option: %s (see --help)\n", argv[i]);
            return 1;
        }
    }

    /* Change directory to BASE_DIR */
    if (chdir(BASE_DIR) != 0) {
        perror("chdir failed to " BASE_DIR);
        return 1;
    }

    /* Game directory selection */
    int internal_w = use_cn ? 320 : 208;
    int internal_h = use_cn ? 240 : 154;
    const char *game_sub = use_cn ? "pc_win32_cn_320x240" : "pc_win32_en";

    char game_path[1024];
    snprintf(game_path, sizeof(game_path), "%s/%s", BASE_DIR, game_sub);

    printf("=================================================================\n");
    printf("         7 Days: Salvation - Native Linux Execution              \n");
    printf("=================================================================\n");
    printf("[*] Version:       %s (%dx%d)\n",
           use_cn ? "High-Res Chinese" : "English Release", internal_w, internal_h);
    printf("[*] Display Mode:  Native Window (Direct Execution)\n");
    printf("[*] Sandboxing:    Bubblewrap unprivileged container\n");
    printf("[*] Storage:       Zero writes to /home or /root\n");
    printf("=================================================================\n");
    printf("Controls:\n");
    printf("  Arrow Keys / WASD : Move / Navigate\n");
    printf("  Enter / Space     : Action / Confirm / Examine\n");
    printf("  Esc / Q           : Menu / Cancel / Exit\n");
    printf("=================================================================\n\n");
    fflush(stdout);

    /* Command string executed inside the sandbox */
    char sh_cmd[2048];
    snprintf(sh_cmd, sizeof(sh_cmd),
             "cd '%s' && exec wine win32.exe",
             game_path);

    /* Run bubblewrap unprivileged container directly */
    const char *bwrap_args[] = {
        "bwrap",
        "--ro-bind", "/", "/",
        "--dev", "/dev",
        "--proc", "/proc",
        "--bind", "/run", "/run",
        "--bind", "/tmp", "/tmp",
        "--bind", BASE_DIR, BASE_DIR,
        "--tmpfs", BASE_DIR "/.wine",
        "--setenv", "WINEPREFIX", BASE_DIR "/.wine",
        "--setenv", "WINEDEBUG", "-all",
        "--setenv", "WINEDLLOVERRIDES", "mscoree,mshtml=",
        "sh", "-c", sh_cmd,
        NULL
    };

    execvp("bwrap", (char *const *)bwrap_args);
    perror("Failed to execute bwrap");
    return 1;
}

