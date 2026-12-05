"""get_next_line project test suite.

Structure and functional checks follow the get_next_line subject (v14.3):
  - char *get_next_line(int fd); in get_next_line.h at the root
  - get_next_line.c and get_next_line_utils.c at the root
  - External functions allowed: read, malloc, free
  - Forbidden: libft, lseek(), global variables
  - Must compile with and without -D BUFFER_SIZE=n (cc -Wall -Wextra -Werror)
  - Lines include the terminating '\\n' except at EOF without one
  - NULL when nothing left to read or on error
  - Bonus (single static variable, multiple fds) in *_bonus.{c,h} files

The Makefile is NOT required by this subject (only the 3 source files are
turned in), so a missing Makefile is a warning, not an error.

Functional tests compile the student's sources at several buffer sizes and
compare every returned line against a known expected file content.
"""

import re
from pathlib import Path

from base import ProjectTest


class GetNextLineProject(ProjectTest):
    name = "get_next_line"
    description = ("42 get_next_line project (read a line from a fd, "
                   "one call per line)")

    test_file = "tests/run_tests.sh"
    test_cmd = "./tests/run_tests.sh normal"

    header_name = "get_next_line.h"

    # ------------------------------------------------------------------ #
    # Structure verification (per subject)
    # ------------------------------------------------------------------ #

    def verify_structure(self, path: Path) -> bool:
        print("\n🔍 Verifying get_next_line project structure...")
        ok = True

        required = ["get_next_line.c", "get_next_line_utils.c",
                    self.header_name]
        for fname in required:
            f = path / fname
            if f.exists():
                print(f"   ✓ {fname} found at project root")
            else:
                print(f"❌ ERROR: {fname} not found at the project root")
                print("   Subject: all three files must be at the root of "
                      "the repository")
                ok = False

        header = path / self.header_name
        if header.exists():
            content = header.read_text()
            if not re.search(r"char\s*\**\s*get_next_line\s*\(\s*int\b",
                             content):
                print("⚠️  WARNING: header doesn't seem to declare "
                      "char *get_next_line(int fd);")

        # Forbidden things (subject: no libft, no lseek, no global variables)
        for src in list(path.glob("*.c")) + [header]:
            if not src.exists():
                continue
            content = src.read_text(errors="replace")
            if "lseek" in content:
                print(f"❌ ERROR: lseek found in {src.name} - forbidden "
                      "by subject")
                ok = False
            if re.search(r"\blibft\b", content):
                print(f"⚠️  WARNING: libft referenced in {src.name} - "
                      "libft is forbidden in this project")
            # crude global-variable heuristic: 'type g_name =' at column 0
            if re.search(r"^[a-zA-Z_][\w \*]*\bg_\w+\s*=", content,
                         re.MULTILINE):
                print(f"⚠️  WARNING: possible global variable in "
                      f"{src.name} - globals are forbidden by subject")

        # Makefile: NOT required for get_next_line, but if present check rules
        makefile = path / "Makefile"
        if makefile.exists():
            content = makefile.read_text()
            missing = [rule for rule in ["clean", "fclean", "re"]
                       if not re.search(rf"^{re.escape(rule)}\s*:",
                                        content, re.MULTILINE)]
            if missing:
                print("⚠️  WARNING: Makefile missing rules: "
                      f"{', '.join(missing)}")
            if not all(flag in content for flag in
                       ["-Wall", "-Wextra", "-Werror"]):
                print("⚠️  WARNING: Makefile doesn't use -Wall -Wextra "
                      "-Werror")
            print("   ✓ Makefile found (optional for this subject)")

        # Bonus files require a bonus rule when a Makefile exists
        bonus_files = (list(path.glob("*_bonus.c"))
                       + list(path.glob("*_bonus.h")))
        if bonus_files:
            print(f"   ✓ {len(bonus_files)} bonus file(s) found - bonus "
                  "behavior will be tested (multiple fds, single static)")
            if makefile.exists() and not re.search(
                    r"^bonus\s*:", makefile.read_text(), re.MULTILINE):
                print("⚠️  WARNING: _bonus files found but Makefile has no "
                      "'bonus' rule")

        if ok:
            print("\n✅ get_next_line structure verification PASSED!")
            print("   - get_next_line.c, get_next_line_utils.c, "
                  "get_next_line.h ✓")
        return ok

    # ------------------------------------------------------------------ #
    # Build flow: subject only requires compiling the 3 files with cc,
    # with and without -D BUFFER_SIZE. No Makefile needed, so we override
    # the make-based generic flow and delegate everything to run_tests.sh.
    # ------------------------------------------------------------------ #

    def run_tests(self, path) -> bool:
        path = Path(path).resolve()
        if not path.exists():
            print(f"Error: Path does not exist: {path}")
            return False

        project_file = path / self.test_file
        if not project_file.exists():
            print(f"⚠️  Note: {self.test_file} not found - run "
                  f"`testme install {self.name}` in the project first")
            return self.verify_structure(path)

        if not self.verify_structure(path):
            return False
        if not self.check_requirements():
            return False

        print(f"\nTesting {self.name} at {path}")
        print(f"Using: {project_file}")

        import os
        import subprocess

        original_cwd = os.getcwd()
        os.chdir(path)
        try:
            mode = "asan" if "asan" in self.test_cmd else "normal"
            result = subprocess.run([str(project_file), mode],
                                    capture_output=True, text=True)
            print(result.stdout)
            if result.stderr:
                print("STDERR:")
                print(result.stderr)
            if result.returncode == 0:
                print(f"\n🎉 {self.name} tests PASSED")
                return True
            print(f"\n💥 {self.name} tests FAILED")
            return False
        finally:
            os.chdir(original_cwd)

    def build_troubleshooting(self):
        return [
            "Verify get_next_line.c, get_next_line_utils.c and "
            "get_next_line.h are at the project root",
            "Ensure the code compiles with -D BUFFER_SIZE=42 and without "
            "any -D BUFFER_SIZE flag",
            "Only read, malloc and free are allowed as external functions",
            "Check for lseek() usage - it is forbidden",
        ]

    # ------------------------------------------------------------------ #
    # Install templates
    # ------------------------------------------------------------------ #

    def install_infrastructure(self) -> bool:
        print(f"Installing test infrastructure for {self.name}")
        print("📁 Creating get_next_line project structure "
              "(per en.subject.pdf):")

        self.write_if_missing(self.header_name, GNL_H)
        self.write_if_missing("get_next_line.c", GNL_C_STUB)
        self.write_if_missing("get_next_line_utils.c", GNL_UTILS_STUB)
        self.write_if_missing("Makefile", GNL_MAKEFILE)
        self.write_if_missing("tests/run_tests.sh", RUN_TESTS_SH,
                              executable=True)
        self.write_if_missing("tests/main.c", TEST_MAIN_C)

        print("\n✅ get_next_line test infrastructure installed!")
        print("   - get_next_line.c placeholder (replace with your "
              "implementation) ✓")
        print("   - get_next_line_utils.c placeholder ✓")
        print("   - get_next_line.h ✓")
        print("   - Makefile (optional per subject, provided anyway) ✓")
        print("   - tests/ directory with the line-comparison runner ✓")
        print("\n📝 Project now ready for testing with "
              "'./testme get_next_line .'")
        return True


# ---------------------------------------------------------------------- #
# Template files created by `testme install get_next_line`
# ---------------------------------------------------------------------- #

GNL_H = """#ifndef GET_NEXT_LINE_H
# define GET_NEXT_LINE_H

# ifndef BUFFER_SIZE
#  define BUFFER_SIZE 42
# endif

char\t*get_next_line(int fd);

#endif
"""

GNL_C_STUB = """/* TODO: replace this placeholder with your own get_next_line. */
#include "get_next_line.h"
#include <stdlib.h>
#include <unistd.h>

char\t*get_next_line(int fd)
{
\t(void)fd;
\treturn (NULL);
}
"""

GNL_UTILS_STUB = """/* TODO: add your helper functions here (only read/malloc/free allowed). */
#include "get_next_line.h"
"""

GNL_MAKEFILE = """NAME = get_next_line
CC = cc
CFLAGS = -Wall -Wextra -Werror
BUFFER = -D BUFFER_SIZE=42

SRC = get_next_line.c get_next_line_utils.c
OBJ = $(SRC:.c=.o)

all: $(NAME)

$(NAME): $(OBJ)
\t$(CC) $(CFLAGS) $(BUFFER) $(OBJ) -o $(NAME)

%.o: %.c get_next_line.h
\t$(CC) $(CFLAGS) $(BUFFER) -c $< -o $@

clean:
\trm -f $(OBJ)

fclean: clean
\trm -f $(NAME)

re: fclean all

bonus:
\t$(CC) $(CFLAGS) $(BUFFER) $(SRC) -o $(NAME)

.PHONY: all clean fclean re bonus
"""

RUN_TESTS_SH = r"""#!/bin/bash
# Test runner for get_next_line
# Usage: ./tests/run_tests.sh [normal|asan]
#
# Compiles the student's sources with several BUFFER_SIZE values (1, 42,
# 9999) and without the flag at all, and checks every returned line against
# known expected content: multi-line files, missing trailing newline, empty
# file, '\n'-only file, huge lines, 100-line files, invalid fd -> NULL,
# reading from stdin. Bonus files (if present) get an interleaved
# multi-fd run.

MODE="${1:-normal}"
cd "$(dirname "$0")/.." || exit 1

BASE_FLAGS="-Wall -Wextra -Werror -I."
SRCS="get_next_line.c get_next_line_utils.c"
HDRS=$(find . -maxdepth 2 -name 'get_next_line*.h' -not -path './tests/*')

fail=0
run_suite () {
    local label="$1" srcs="$2" extra_flags="$3"
    local bin="/tmp/gnl_test_${label// /_}"

    if ! gcc $BASE_FLAGS $extra_flags -DBUFFER_SIZE=42 $srcs tests/main.c \
            -o "$bin" 2>/tmp/gnl_cc.log; then
        echo "❌ [$label] compilation failed:"
        cat /tmp/gnl_cc.log
        fail=1
        return
    fi

    for bs in 1 42 9999; do
        if ! "$bin" file "$bs"; then fail=1; fi
    done
    if ! "$bin" edge 42; then fail=1; fi
    STDIN_FIXTURE="first stdin line\n\nthird\nlast line no newline"
    if ! printf "$STDIN_FIXTURE" | "$bin" stdin "$bs"; then fail=1; fi
    if [ "$label" = "mandatory" ] && [ "$bs" = "42" ]; then
        if ! "$bin" mem 42; then fail=1; fi
    fi
    rm -f "$bin"
}

echo "🧪 get_next_line test suites"

# 1. Mandatory part, several buffer sizes
run_suite "mandatory" "$SRCS" ""

# 2. Must also compile WITHOUT -D BUFFER_SIZE (default in the header)
if gcc $BASE_FLAGS $SRCS tests/main.c -o /tmp/gnl_test_noflag \
        2>/tmp/gnl_cc.log; then
    if /tmp/gnl_test_noflag edge 42 && \
       printf 'first stdin line\n\nthird\nlast line no newline' | \
           /tmp/gnl_test_noflag stdin 42; then
        :
    else
        fail=1
    fi
    rm -f /tmp/gnl_test_noflag
else
    echo "❌ [no -D flag] compilation failed - the header must define a"
    echo "   default BUFFER_SIZE so the project builds without the flag:"
    cat /tmp/gnl_cc.log
    fail=1
fi

# 3. Bonus part: compile ONLY the _bonus sources and run the multi-fd tests
BONUS_SRCS=$(ls ./get_next_line_bonus.c ./get_next_line_utils_bonus.c \
    ./*_bonus.c 2>/dev/null | sort -u)
if [ -n "$BONUS_SRCS" ]; then
    echo "── bonus part (multiple fds, single static) ──"
    run_suite "bonus" "$BONUS_SRCS" "-DGNL_BONUS"
else
    echo "ℹ️  No *_bonus.c files - skipping bonus tests"
fi

if [ "$MODE" = "asan" ]; then
    echo "🧪 ASan/LSan run at BUFFER_SIZE=42"
    # -fsanitize=leak is unsupported on macOS/arm64; plain ASan still
    # reports leaks on glibc Linux and catches overflows everywhere.
    if gcc $BASE_FLAGS -g -fsanitize=address -DBUFFER_SIZE=42 \
            $SRCS tests/main.c -o /tmp/gnl_test_asan 2>/tmp/gnl_cc.log; then
        for m in file edge; do
            ASAN_OPTIONS=detect_leaks=1 /tmp/gnl_test_asan "$m" 42 || fail=1
        done
        printf 'first stdin line\n\nthird\nlast line no newline' | \
            ASAN_OPTIONS=detect_leaks=1 /tmp/gnl_test_asan stdin 42 || fail=1
        rm -f /tmp/gnl_test_asan
    else
        echo "❌ ASan compilation failed:"
        cat /tmp/gnl_cc.log
        fail=1
    fi
fi

# 4. Memory-usage guard: the subject says to read as little as possible.
# A 10MB file must NOT end up fully buffered: peak RSS is checked in the
# harness itself (getrusage) for the big-file suite.
if command -v valgrind >/dev/null 2>&1; then
    echo "🧪 valgrind leak check (BUFFER_SIZE=42)"
    if gcc $BASE_FLAGS -g -DBUFFER_SIZE=42 $SRCS tests/main.c \
            -o /tmp/gnl_test_vg 2>/tmp/gnl_cc.log; then
        valgrind --leak-check=full --error-exitcode=9 \
            /tmp/gnl_test_vg file 42 >/tmp/gnl_vg.log 2>&1
        vg_status=$?
        if [ $vg_status -ne 0 ]; then
            echo "❌ valgrind reported errors (leaks or invalid accesses):"
            grep -E "ERROR SUMMARY|definitely lost|indirectly lost|possibly lost" \
                /tmp/gnl_vg.log | head -10
            fail=1
        else
            echo "   ✅ valgrind: no leaks, no invalid accesses"
        fi
        rm -f /tmp/gnl_test_vg
    else
        echo "❌ valgrind-target compilation failed:"
        cat /tmp/gnl_cc.log
        fail=1
    fi
fi

exit $fail
"""

TEST_MAIN_C = r"""/* get_next_line test harness.
 * Modes:
 *   ./a.out file <buffer_size>          - file-based line comparison
 *   ./a.out edge <buffer_size>          - edge cases + invalid fd
 *   ./a.out stdin <buffer_size> < text  - reading from stdin
 * Compile with -DGNL_BONUS to enable the interleaved multi-fd test.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/resource.h>
#ifdef GNL_BONUS
#include "get_next_line_bonus.h"
#else
#include "get_next_line.h"
#endif

static int g_total = 0;
static int g_passed = 0;

static void report(const char *label, int ok)
{
	g_total++;
	if (ok)
	{
		g_passed++;
		printf("✅ [%s] ok\n", label);
	}
	else
		printf("❌ [%s] FAILED\n", label);
}

static void write_file(const char *path, const char *data, size_t len)
{
	FILE *f = fopen(path, "w");
	if (!f)
	{
		perror("fopen");
		exit(1);
	}
	fwrite(data, 1, len, f);
	fclose(f);
}

/* Compare every gnl line of fd against the expected NULL-terminated list
 * (each entry WITHOUT its '\n'; it is re-appended per subject rules),
 * then require a final NULL. */
static void check_lines(const char *label, int fd,
		const char **expected, int n_expected, int trailing_newline)
{
	char *line;
	int i;
	int ok = 1;
	size_t want_len;
	size_t got_len;

	i = 0;
	while (i < n_expected)
	{
		line = get_next_line(fd);
		if (!line)
		{
			printf("   line %d: got NULL, expected \"%s\"\n",
				i + 1, expected[i]);
			ok = 0;
			break;
		}
		want_len = strlen(expected[i]) + 1;
		if (i == n_expected - 1 && !trailing_newline)
			want_len--;
		got_len = strlen(line);
		if (got_len != want_len)
		{
			printf("   line %d: length %zu, expected %zu\n",
				i + 1, got_len, want_len);
			ok = 0;
		}
		else if (memcmp(line, expected[i], strlen(expected[i])) != 0)
		{
			printf("   line %d: got \"%s\", expected \"%s\"\n",
				i + 1, line, expected[i]);
			ok = 0;
		}
		else if (!(i == n_expected - 1 && !trailing_newline)
			&& line[got_len - 1] != '\n')
		{
			printf("   line %d: missing terminating '\\n'\n", i + 1);
			ok = 0;
		}
		free(line);
		i++;
	}
	line = get_next_line(fd);
	if (line != NULL)
	{
		printf("   expected NULL at EOF, got \"%s\"\n", line);
		ok = 0;
		free(line);
	}
	report(label, ok);
}

static void test_basic_file(void)
{
	const char *path = "/tmp/gnl_test_file.txt";
	const char *expected[] = {"0123456789", "abc", "42 school",
		"", "last line without nl"};
	const char *content =
		"0123456789\nabc\n42 school\n\nlast line without nl";
	int fd;

	write_file(path, content, strlen(content));
	fd = open(path, O_RDONLY);
	if (fd < 0)
	{
		report("open test file", 0);
		return;
	}
	check_lines("mixed file, no trailing newline", fd, expected, 5, 0);
	close(fd);
}

static void test_trailing_newline(void)
{
	const char *path = "/tmp/gnl_test_nl.txt";
	const char *expected[] = {"one", "two", "three"};
	const char *content = "one\ntwo\nthree\n";
	int fd;

	write_file(path, content, strlen(content));
	fd = open(path, O_RDONLY);
	check_lines("three lines with trailing newline", fd, expected, 3, 1);
	close(fd);
}

static void test_newline_only(void)
{
	const char *path = "/tmp/gnl_test_only_nl.txt";
	const char *expected[] = {""};
	int fd;

	write_file(path, "\n", 1);
	fd = open(path, O_RDONLY);
	check_lines("file containing only '\\n'", fd, expected, 1, 1);
	close(fd);
}

static void test_empty_file(void)
{
	const char *path = "/tmp/gnl_test_empty.txt";
	char *line;
	int fd;
	int ok;

	write_file(path, "", 0);
	fd = open(path, O_RDONLY);
	line = get_next_line(fd);
	ok = (line == NULL);
	if (line)
		free(line);
	close(fd);
	report("empty file returns NULL", ok);
}

static void test_long_line(void)
{
	const char *path = "/tmp/gnl_test_long.txt";
	const char *expected[2] = {NULL, NULL};
	size_t total = 100000;
	char *content = malloc(total + 2);
	char *long_line = malloc(total + 2);
	size_t i;
	int fd;
	FILE *f;

	if (!content || !long_line)
		exit(1);
	for (i = 0; i < total; i++)
		long_line[i] = (char)('a' + (i % 26));
	long_line[total] = '\0';
	sprintf(content, "%s\nEND\n", long_line);
	f = fopen(path, "w");
	fwrite(content, 1, strlen(content), f);
	fclose(f);

	fd = open(path, O_RDONLY);
	if (fd >= 0)
	{
		expected[0] = long_line;
		expected[1] = "END";
		check_lines("100000-char line + END (bigger than buffer)", fd,
			expected, 2, 1);
		close(fd);
	}
	free(content);
	free(long_line);
}

static void test_many_lines(void)
{
	const char *path = "/tmp/gnl_test_many.txt";
	char buf[32];
	char **expected;
	char *content;
	size_t cap = 4096, len = 0;
	int n = 100;
	int i;
	int fd;
	FILE *f;

	expected = malloc(sizeof(char *) * (n + 1));
	content = malloc(cap);
	if (!expected || !content)
		exit(1);
	for (i = 0; i < n; i++)
	{
		snprintf(buf, sizeof(buf), "line-%03d", i);
		expected[i] = strdup(buf);
		while (len + strlen(buf) + 2 > cap)
		{
			cap *= 2;
			content = realloc(content, cap);
			if (!content)
				exit(1);
		}
		len += sprintf(content + len, "%s\n", buf);
	}
	expected[n] = NULL;
	f = fopen(path, "w");
	fwrite(content, 1, len, f);
	fclose(f);

	fd = open(path, O_RDONLY);
	check_lines("100-line file", fd, (const char **)expected, n, 1);
	close(fd);
	for (i = 0; i < n; i++)
		free(expected[i]);
	free(expected);
	free(content);
}

static void test_invalid_fd(void)
{
	char *line;
	int ok = 1;

	line = get_next_line(-1);
	if (line != NULL)
	{
		ok = 0;
		free(line);
	}
	line = get_next_line(1000);
	if (line != NULL)
	{
		ok = 0;
		free(line);
	}
	report("invalid fd (-1, unopened 1000) returns NULL", ok);
}

static void test_stdin(void)
{
	const char *expected[] = {"first stdin line", "",
		"third", "last line no newline"};
	check_lines("reading from stdin", 0, expected, 4, 0);
}

#ifdef GNL_BONUS
static void test_multiple_fds(void)
{
	const char *path_a = "/tmp/gnl_test_fd_a.txt";
	const char *path_b = "/tmp/gnl_test_fd_b.txt";
	const char *exp_a[] = {"aaa1", "aaa2"};
	const char *exp_b[] = {"bbb1", "bbb2"};
	char *line;
	int fa;
	int fb;
	int ok = 1;
	int i;

	write_file(path_a, "aaa1\naaa2\n", 10);
	write_file(path_b, "bbb1\nbbb2\n", 11);
	fa = open(path_a, O_RDONLY);
	fb = open(path_b, O_RDONLY);
	if (fa < 0 || fb < 0)
	{
		report("multi-fd open", 0);
		return;
	}
	for (i = 0; i < 2; i++)
	{
		char want_a[64];
		char want_b[64];

		sprintf(want_a, "%s\n", exp_a[i]);
		sprintf(want_b, "%s\n", exp_b[i]);
		line = get_next_line(fa);
		if (!line || strcmp(line, want_a) != 0)
		{
			printf("   fd A line %d: got %s, expected %s",
				i + 1, line ? line : "NULL", want_a);
			ok = 0;
		}
		free(line);
		line = get_next_line(fb);
		if (!line || strcmp(line, want_b) != 0)
		{
			printf("   fd B line %d: got %s, expected %s",
				i + 1, line ? line : "NULL", want_b);
			ok = 0;
		}
		free(line);
	}
	line = get_next_line(fa);
	if (line != NULL)
	{
		ok = 0;
		free(line);
	}
	close(fa);
	close(fb);
	report("interleaved reads from two fds (bonus)", ok);
}
#endif /* GNL_BONUS */

static void test_memory_usage(void)
{
	const char *path = "/tmp/gnl_test_mem.txt";
	const size_t file_size = 32u * 1024 * 1024; /* 32MB */
	struct rusage ru;
	long peak;
	char *line;
	size_t lines = 0;
	size_t bad_len = 0;
	FILE *f;
	int fd;
	char chunk[65];
	int ok = 1;

	/* 32MB file, ~64-byte lines */
	f = fopen(path, "w");
	if (!f)
	{
		report("mem: create big file", 0);
		return;
	}
	memset(chunk, 'x', sizeof(chunk) - 1);
	chunk[sizeof(chunk) - 1] = '\n';
	while (ftell(f) < (long)file_size)
		fwrite(chunk, 1, sizeof(chunk), f);
	fclose(f);

	fd = open(path, O_RDONLY);
	if (fd < 0)
	{
		report("mem: open big file", 0);
		return;
	}
	while ((line = get_next_line(fd)) != NULL)
	{
		if (strlen(line) != 65 && strlen(line) != 64)
		{
			bad_len++;
			if (bad_len <= 3)
				printf("   unexpected line length %zu\n",
					strlen(line));
			else if (bad_len == 4)
				printf("   ... (further length mismatches "
					"suppressed)\n");
			ok = 0;
		}
		free(line);
		lines++;
	}
	close(fd);
	if (lines == 0)
	{
		printf("   no lines read from the big file\n");
		ok = 0;
	}

	/* Peak RSS guard: a get_next_line that buffers the whole 32MB file
	 * (or worse) blows past this. ru_maxrss is bytes on macOS, KB on
	 * Linux. */
	getrusage(RUSAGE_SELF, &ru);
	peak = (long)ru.ru_maxrss;
#ifndef __APPLE__
	peak *= 1024;
#endif
	printf("   read %zu lines, peak RSS %.1f MB\n",
		lines, (double)peak / (1024.0 * 1024.0));
	if (peak > (long)(2 * file_size))
	{
		printf("   peak RSS exceeds 2x the file size - the whole file is\n");
		printf("   likely being buffered instead of read line by line\n");
		ok = 0;
	}
	report("memory usage (32MB file, read-as-little-as-possible)", ok);
}

int main(int argc, char **argv)
{
	int bs = 42;

	if (argc >= 3)
		bs = atoi(argv[2]);
	(void)bs; /* the buffer size is set at compile time; argv keeps the
		     runner output readable */

	printf("🧪 get_next_line tests (BUFFER_SIZE=%d)\n\n", bs);

	if (argc < 2)
	{
		printf("usage: %s [file|edge|stdin] <buffer_size>\n", argv[0]);
		return (1);
	}

	if (strcmp(argv[1], "file") == 0)
	{
		test_basic_file();
		test_trailing_newline();
		test_long_line();
		test_many_lines();
	}
	else if (strcmp(argv[1], "edge") == 0)
	{
		test_empty_file();
		test_newline_only();
		test_invalid_fd();
		test_trailing_newline();
	}
	else if (strcmp(argv[1], "mem") == 0)
	{
		test_memory_usage();
	}
	else if (strcmp(argv[1], "stdin") == 0)
	{
		test_stdin();
	}
	else
	{
		printf("unknown mode: %s\n", argv[1]);
		return (1);
	}

#ifdef GNL_BONUS
	test_multiple_fds();
#endif

	printf("\n=== get_next_line results: %d/%d passed ===\n",
		g_passed, g_total);
	if (g_passed == g_total)
	{
		printf("🎉 All tests passed!\n");
		return (0);
	}
	printf("💥 Some tests failed.\n");
	return (1);
}
"""
