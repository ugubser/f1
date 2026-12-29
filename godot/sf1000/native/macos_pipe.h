#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>

static int nonblocking_fifo(int fd)
{
    struct stat info;
    int flags = fcntl(fd, F_GETFL);
    return flags >= 0 && !fstat(fd, &info) && S_ISFIFO(info.st_mode) &&
           !fcntl(fd, F_SETFL, flags | O_NONBLOCK);
}
