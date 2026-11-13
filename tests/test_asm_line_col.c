/* Private parser-cache tests against the original scalar column rules. */
#include "../quickjs.c"
#include <sys/mman.h>
#include <unistd.h>

static unsigned checks;

static int oracle(const uint8_t *buf, size_t len, int *column)
{
    int line = 0;
    *column = 0;
    for (size_t i = 0; i < len; i++) {
        if (buf[i] == '\n') {
            line++;
            *column = 0;
        } else if (buf[i] < 0x80 || buf[i] >= 0xc0) {
            (*column)++;
        }
    }
    return line;
}

static void compare(int line, int column, int expected_line,
                    int expected_column)
{
    checks++;
    if (line != expected_line || column != expected_column) {
        fprintf(stderr, "line/column mismatch: got %d:%d, expected %d:%d\n",
                line, column, expected_line, expected_column);
        abort();
    }
}

static void verify(const uint8_t *buf, size_t len)
{
    int column, expected_column;
    int expected_line = oracle(buf, len, &expected_column);
    int line = get_line_col(&column, buf, len);
    compare(line, column, expected_line, expected_column);
    if (!buf)
        return;

    GetLineColCache cache = { .ptr = buf, .buf_start = buf };
    line = get_line_col_cached(&cache, &column, buf + len);
    compare(line, column, expected_line, expected_column);
    /* First rewind to the beginning, then revisit every source position. */
    for (size_t pos = 0; pos <= len; pos++) {
        expected_line = oracle(buf, pos, &expected_column);
        line = get_line_col_cached(&cache, &column, buf + pos);
        compare(line, column, expected_line, expected_column);
    }
}

int main(void)
{
    uint8_t data[8192];
    uint32_t random = 12345;
    for (int mode = 0; mode < 3; mode++) {
        for (size_t i = 0; i < sizeof(data); i++) {
            random = random * 1664525u + 1013904223u;
            data[i] = mode == 0 ? 'A' + i % 26 :
                      mode == 1 ? i : random >> 24;
        }
        for (size_t offset = 0; offset < 32; offset++) {
            for (size_t len = 0; len <= 256; len++)
                verify(data + offset, len);
        }
        GetLineColCache cache = { .ptr = data, .buf_start = data };
        for (unsigned i = 0; i < 5000; i++) {
            int column, expected_column;
            random = random * 1664525u + 1013904223u;
            size_t pos = random % sizeof(data);
            int expected_line = oracle(data, pos, &expected_column);
            int line = get_line_col_cached(&cache, &column, data + pos);
            compare(line, column, expected_line, expected_column);
        }
    }
    verify(NULL, 0);

    long page_size = sysconf(_SC_PAGESIZE);
    if (page_size <= 0)
        abort();
    size_t page = page_size;
    uint8_t *mapping = mmap(NULL, 3 * page, PROT_NONE,
                            MAP_ANON | MAP_PRIVATE, -1, 0);
    if (mapping == MAP_FAILED)
        abort();
    uint8_t *buf = mapping + page;
    if (mprotect(buf, page, PROT_READ | PROT_WRITE))
        abort();
    memset(buf, 'A', page);
    for (size_t len = 0; len <= 96; len++) {
        verify(buf + page - len, len);
        verify(buf, len);
    }
    munmap(mapping, 3 * page);
    printf("linecol oracle: %u checks passed\n", checks);
    return 0;
}
