/* 1 = new record, 0 = idle, -1 = EOF, -2 = error. */
static int pipe_ready(void)
{
    return GetFileType(GetStdHandle(STD_INPUT_HANDLE)) == FILE_TYPE_PIPE;
}

static int read_latest(uint8_t *frame, DWORD size)
{
    HANDLE input = GetStdHandle(STD_INPUT_HANDLE);
    DWORD available, n;
    if (!PeekNamedPipe(input, NULL, 0, NULL, &available, NULL))
        return GetLastError() == ERROR_BROKEN_PIPE ? -1 : -2;
    if (available < size) return 0;
    do {
        if (!ReadFile(input, frame, size, &n, NULL) || n != size) return -2;
        available -= size;
    } while (available >= size);
    return 1;
}
