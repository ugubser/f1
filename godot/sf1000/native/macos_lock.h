/* The standalone motor experiment must exclude both Drive helpers. */
#include <fcntl.h>
#include <sys/file.h>
#include <unistd.h>

static int lock_helper(int force)
{
    NSString *name = force ? @"drive-sf1000-force.lock" : @"drive-sf1000-display.lock";
    NSString *path = [NSTemporaryDirectory() stringByAppendingPathComponent:name];
    int fd = open(path.fileSystemRepresentation, O_CREAT | O_NOFOLLOW | O_RDWR | O_CLOEXEC, 0600);
    if (fd < 0) return -1;
    if (flock(fd, LOCK_EX | LOCK_NB)) {
        close(fd);
        return -1;
    }
    return fd;
}
