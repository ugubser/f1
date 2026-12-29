/* One-way selection and heartbeat from the foreground Drive panel. A short
 * FIFO record never supplies motor parameters or button state. Only the
 * physical wheel can provide a fresh tap, release and deliberate hold. */
#include <errno.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>

enum { PANEL_TIMEOUT_MS = 160 };
enum panel_stop { PANEL_RUNNING, PANEL_CLOSED, PANEL_EXPIRED };
struct panel_link {
    enum bench_effect selected;
    uint64_t last;
    enum panel_stop stopped;
};

static int nonblocking_fifo(int fd)
{
    struct stat info;
    int flags = fcntl(fd, F_GETFL);
    return flags >= 0 && !fstat(fd, &info) && S_ISFIFO(info.st_mode) &&
           !fcntl(fd, F_SETFL, flags | O_NONBLOCK);
}

/* Check the old deadline before accepting more input. A backlog cannot
 * revive a stopped session. One invalid byte, EOF or changed choice ends it. */
static int panel_poll(struct panel_link *link, int fd, uint64_t now)
{
    if (link->stopped) return 0;
    if (link->selected && (now < link->last || now - link->last >= PANEL_TIMEOUT_MS))
        link->stopped = PANEL_EXPIRED;
    unsigned char buf[32];
    while (!link->stopped) {
        ssize_t n = read(fd, buf, sizeof buf);
        if (n < 0 && errno == EINTR) continue;
        if (n < 0 && errno == EAGAIN) return 1;
        if (n <= 0 || n == (ssize_t)sizeof buf) { link->stopped = PANEL_CLOSED; break; }
        for (ssize_t i = 0; i < n; ++i) {
            enum bench_effect e = buf[i] == 'S' ? TEST_SPRING : buf[i] == 'D' ? TEST_DAMPER : TEST_NONE;
            if (!e || (link->selected && link->selected != e)) {
                link->stopped = PANEL_CLOSED;
                break;
            }
            link->selected = e;
            link->last = now;
        }
    }
    return 0;
}
