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
# reading from stdin, and a 32MB memory-usage guard. Bonus files (if
# present) get an interleaved multi-fd run.

MODE="${1:-normal}"
cd "$(dirname "$0")/.." || exit 1

LINE="────────────────────────────────────────────────────────"
BASE_FLAGS="-Wall -Wextra -Werror -I."
SRCS="get_next_line.c get_next_line_utils.c"
HDRS=$(find . -maxdepth 2 -name 'get_next_line*.h' -not -path './tests/*')

# watchdog: kill a harness run that takes > 120s (broken implementations
# can loop forever). perl exists on macOS and virtually every Linux.
with_timeout () {
    perl -e 'alarm shift; exec @ARGV' 120 "$@"
}

# results table: one entry per suite run
RESULT_ROWS=()
fail=0

record () {  # record <suite> <status(0/1)>
    if [ "$2" -eq 0 ]; then
        RESULT_ROWS+=("  $1  PASS")
    else
        RESULT_ROWS+=("  $1  FAIL")
        fail=1
    fi
}

run_suite () {
    local label="$1" srcs="$2" extra_flags="$3" tag="$4"
    local bin="/tmp/gnl_test_${label// /_}"

    if ! gcc $BASE_FLAGS $extra_flags -DBUFFER_SIZE=42 $srcs tests/main.c \
            -o "$bin" 2>/tmp/gnl_cc.log; then
        echo "$LINE"
        echo " COMPILATION FAILED ($tag)"
        echo "$LINE"
        echo "The tester could not compile your code with:"
        echo "  gcc -Wall -Wextra -Werror -DBUFFER_SIZE=42 $srcs tests/main.c"
        echo
        cat /tmp/gnl_cc.log | sed 's/^/    /'
        record "$tag" 1
        return
    fi

    for bs in 1 42 9999; do
        echo "$LINE"
        echo " SUITE  file reading  ·  BUFFER_SIZE=$bs$tag"
        echo "$LINE"
        with_timeout "$bin" file "$bs"; status=$?
        if [ $status -ge 124 ] && [ $status -le 150 ]; then
            echo "  ⏱️  TIMEOUT: the test did not finish in 120s — your"
            echo "     get_next_line is likely stuck in an infinite loop."
        fi
        record "  file reading  ·  BUFFER_SIZE=$(printf '%-7s' $bs)$tag" $status
    done
    echo "$LINE"
    echo " SUITE  edge cases$tag"
    echo "$LINE"
    with_timeout "$bin" edge 42; status=$?
    record "  edge cases (empty, \\n-only, invalid fd)$tag" $status
    echo "$LINE"
    echo " SUITE  stdin$tag"
    echo "$LINE"
    printf 'first stdin line\n\nthird\nlast line no newline' | with_timeout "$bin" stdin 42
    record "  stdin$tag" $?
    if [ "$label" = "mandatory" ]; then
        echo "$LINE"
        echo " SUITE  memory usage  ·  32MB file$tag"
        echo "$LINE"
        with_timeout "$bin" mem 42; status=$?
        record "  memory usage (32MB file, peak RSS guard)$tag" $status
    fi
    rm -f "$bin"
}

echo "$LINE"
echo " get_next_line — TestMe"
echo "$LINE"

# 1. Mandatory part, several buffer sizes
run_suite "mandatory" "$SRCS" "" "  ·  mandatory"

# 2. Must also compile WITHOUT -D BUFFER_SIZE (default in the header)
echo "$LINE"
echo " SUITE  compile without -D BUFFER_SIZE (header default)"
echo "$LINE"
if gcc $BASE_FLAGS $SRCS tests/main.c -o /tmp/gnl_test_noflag \
        2>/tmp/gnl_cc.log; then
    edge_ok=1; stdin_ok=1
    with_timeout /tmp/gnl_test_noflag edge 42 || edge_ok=0
    printf 'first stdin line\n\nthird\nlast line no newline' | \
        with_timeout /tmp/gnl_test_noflag stdin 42 || stdin_ok=0
    rm -f /tmp/gnl_test_noflag
    if [ $edge_ok -eq 1 ] && [ $stdin_ok -eq 1 ]; then
        record "  compile without -D BUFFER_SIZE" 0
    else
        record "  compile without -D BUFFER_SIZE" 1
    fi
else
    echo "The subject requires the project to compile WITHOUT -D BUFFER_SIZE."
    echo "Add a default in get_next_line.h, e.g.:"
    echo
    echo "    # ifndef BUFFER_SIZE"
    echo "    #  define BUFFER_SIZE 42"
    echo "    # endif"
    echo
    sed 's/^/    /' /tmp/gnl_cc.log
    record "  compile without -D BUFFER_SIZE" 1
fi

# 3. Bonus part: compile ONLY the _bonus sources and run the multi-fd tests
BONUS_SRCS=$(ls ./get_next_line_bonus.c ./get_next_line_utils_bonus.c \
    ./*_bonus.c 2>/dev/null | sort -u)
if [ -n "$BONUS_SRCS" ]; then
    run_suite "bonus" "$BONUS_SRCS" "-DGNL_BONUS" "  ·  bonus"
else
    echo "ℹ️  No *_bonus.c files - bonus part not tested"
    RESULT_ROWS+=("  bonus (multi-fd)                                      SKIPPED")
fi

# ASan / leak run
if [ "$MODE" = "asan" ]; then
    echo "$LINE"
    echo " SUITE  AddressSanitizer + leak check  ·  BUFFER_SIZE=42"
    echo "$LINE"
    # -fsanitize=leak is unsupported on macOS/arm64; plain ASan still
    # reports leaks on glibc Linux and catches overflows everywhere.
    if gcc $BASE_FLAGS -g -fsanitize=address -DBUFFER_SIZE=42 \
            $SRCS tests/main.c -o /tmp/gnl_test_asan 2>/tmp/gnl_cc.log; then
        asan_fail=0
        for m in file edge; do
            ASAN_OPTIONS=detect_leaks=1 /tmp/gnl_test_asan "$m" 42 || asan_fail=1
        done
        printf 'first stdin line\n\nthird\nlast line no newline' | \
            ASAN_OPTIONS=detect_leaks=1 /tmp/gnl_test_asan stdin 42 || asan_fail=1
        rm -f /tmp/gnl_test_asan
        record "  ASan + leak check" $asan_fail
    else
        echo "ASan compilation failed:"
        sed 's/^/    /' /tmp/gnl_cc.log
        record "  ASan + leak check" 1
    fi
fi

# valgrind leak check (when available)
if command -v valgrind >/dev/null 2>&1; then
    echo "$LINE"
    echo " SUITE  valgrind leak check  ·  BUFFER_SIZE=42"
    echo "$LINE"
    if gcc $BASE_FLAGS -g -DBUFFER_SIZE=42 $SRCS tests/main.c \
            -o /tmp/gnl_test_vg 2>/tmp/gnl_cc.log; then
        valgrind --leak-check=full --error-exitcode=9 \
            /tmp/gnl_test_vg file 42 >/tmp/gnl_vg.log 2>&1
        vg_status=$?
        if [ $vg_status -ne 0 ]; then
            echo "valgrind reported errors (leaks or invalid accesses):"
            grep -E "ERROR SUMMARY|definitely lost|indirectly lost|possibly lost" \
                /tmp/gnl_vg.log | head -10 | sed 's/^/    /'
        fi
        record "  valgrind (leaks + invalid accesses)" $vg_status
        rm -f /tmp/gnl_test_vg
    else
        echo "valgrind-target compilation failed:"
        sed 's/^/    /' /tmp/gnl_cc.log
        record "  valgrind (leaks + invalid accesses)" 1
    fi
fi

# Final recap
echo
echo "══════════════════════════════════════════════════════════"
echo " RESULT SUMMARY"
echo "══════════════════════════════════════════════════════════"
for row in "${RESULT_ROWS[@]}"; do echo "$row"; done
echo "══════════════════════════════════════════════════════════"
if [ $fail -eq 0 ]; then
    echo "🎉 ALL TESTS PASSED"
else
    echo "💥 SOME SUITES FAILED — see the failure details above each"
    echo "   suite's summary line (expected vs got)."
fi
exit $fail
"""

TEST_MAIN_C = r"""/* get_next_line test harness - gradeMe-style output.
 *
 * Modes:
 *   ./a.out file <buffer_size>          - file-based line comparison
 *   ./a.out edge <buffer_size>          - edge cases + invalid fd
 *   ./a.out mem  <buffer_size>          - 32MB memory-usage guard
 *   ./a.out stdin <buffer_size> < text  - reading from stdin
 * Compile with -DGNL_BONUS to enable the interleaved multi-fd test.
 *
 * Output format: every test is listed as "[n/N] name ......... OK",
 * failures print an "expected vs got" diff block at the end of the run.
 */
#include <stdio.h>
#include <stdarg.h>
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

# define MAX_DETAILS 64

typedef struct s_detail {
	char	text[512];
} t_detail;

static int g_index = 0;
static int g_total = 0;
static int g_passed = 0;
static int g_failed = 0;
static t_detail g_details[MAX_DETAILS];
static int g_n_details = 0;

static void add_detail(const char *fmt, ...)
{
	va_list ap;
	t_detail *d;

	if (g_n_details >= MAX_DETAILS)
		return;
	d = &g_details[g_n_details++];
	va_start(ap, fmt);
	vsnprintf(d->text, sizeof(d->text), fmt, ap);
	va_end(ap);
}

static void finish_test(const char *label, int ok)
{
	g_index++;
	g_total++;
	if (ok)
	{
		g_passed++;
		printf("[%2d] %-55s OK\n", g_index, label);
	}
	else
	{
		g_failed++;
		printf("[%2d] %-55s FAIL\n", g_index, label);
	}
}

static void print_details(void)
{
	int i;

	if (g_n_details == 0)
		return;
	printf("\n  ── failure details ──────────────────────────────────\n");
	i = 0;
	while (i < g_n_details)
	{
		printf("  %s\n", g_details[i].text);
		i++;
	}
	if (g_n_details >= MAX_DETAILS)
		printf("  ... (details truncated)\n");
	printf("\n");
}

static void suite_summary(void)
{
	printf("\n  %d/%d tests passed\n", g_passed, g_total);
	if (g_failed == 0)
		printf("  ✅ suite OK\n\n");
	else
		printf("  ❌ suite FAILED — details above\n\n");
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

/* Compare every gnl line of fd against the expected list (each entry
 * WITHOUT its '\n'; it is re-appended per subject rules), then require a
 * final NULL. Records per-line diffs into the details buffer. */
static void check_lines(const char *label, int fd,
		const char **expected, int n_expected, int trailing_newline)
{
	char *line;
	char exp_repr[128];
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
			snprintf(exp_repr, sizeof(exp_repr), "%s%s",
				expected[i],
				(i == n_expected - 1 && !trailing_newline)
					? "" : "\\n");
			add_detail("✗ %s, case: line %d/%d", label, i + 1,
				n_expected);
			add_detail("    expected: \"%s\" (len %zu)",
				exp_repr, strlen(expected[i])
				+ ((i == n_expected - 1 && !trailing_newline)
					? 0 : 1));
			add_detail("    got     : NULL");
			ok = 0;
			break;
		}
		want_len = strlen(expected[i]) + 1;
		if (i == n_expected - 1 && !trailing_newline)
			want_len--;
		got_len = strlen(line);
		if (got_len != want_len)
		{
			snprintf(exp_repr, sizeof(exp_repr), "%s%s",
				expected[i],
				(i == n_expected - 1 && !trailing_newline)
					? "" : "\\n");
			add_detail("✗ %s, case: line %d/%d (length)",
				label, i + 1, n_expected);
			add_detail("    expected: \"%s\" (len %zu)",
				exp_repr, want_len);
			add_detail("    got     : \"%s\" (len %zu)", line,
				got_len);
			ok = 0;
		}
		else if (memcmp(line, expected[i], strlen(expected[i])) != 0)
		{
			snprintf(exp_repr, sizeof(exp_repr), "%s%s",
				expected[i],
				(i == n_expected - 1 && !trailing_newline)
					? "" : "\\n");
			add_detail("✗ %s, case: line %d/%d (content)",
				label, i + 1, n_expected);
			add_detail("    expected: \"%s\"", exp_repr);
			add_detail("    got     : \"%s\"", line);
			ok = 0;
		}
		else if (!(i == n_expected - 1 && !trailing_newline)
			&& line[got_len - 1] != '\n')
		{
			add_detail("✗ %s, case: line %d/%d (terminating "
				"'\\n' missing)", label, i + 1, n_expected);
			add_detail("    expected: \"%s\\n\"", expected[i]);
			add_detail("    got     : \"%s\"", line);
			ok = 0;
		}
		free(line);
		i++;
	}
	line = get_next_line(fd);
	if (line != NULL)
	{
		add_detail("✗ %s, case: after the last line", label);
		add_detail("    expected: NULL (nothing left to read)");
		add_detail("    got     : \"%s\"", line);
		ok = 0;
		free(line);
	}
	finish_test(label, ok);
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
		finish_test("mixed file, no trailing newline", 0);
		add_detail("✗ could not open the test file (harness error)");
		return;
	}
	check_lines("mixed file, no trailing newline", fd, expected, 5, 0);
	close(fd);
}

static void test_trailing_newline(void)
{
	const char *path = "/tmp/gnl_test_nl.txt";
	const char *expected[] = {"one", "two", "three"};
	int fd;

	write_file(path, "one\ntwo\nthree\n", 14);
	fd = open(path, O_RDONLY);
	check_lines("three lines with trailing newline", fd, expected, 3,
		1);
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
	if (!ok)
		add_detail("✗ empty file, case: first call\n"
			"    expected: NULL\n    got     : \"%s\"", line);
	if (line)
		free(line);
	close(fd);
	finish_test("empty file returns NULL", ok);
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
		check_lines("100000-char line + END (bigger than buffer)",
			fd, expected, 2, 1);
		close(fd);
	}
	else
		finish_test("100000-char line + END (bigger than buffer)", 0);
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
		add_detail("✗ invalid fd, case: fd = -1\n"
			"    expected: NULL\n    got     : \"%s\"", line);
		ok = 0;
		free(line);
	}
	line = get_next_line(1000);
	if (line != NULL)
	{
		add_detail("✗ invalid fd, case: fd = 1000 (never opened)\n"
			"    expected: NULL\n    got     : \"%s\"", line);
		ok = 0;
		free(line);
	}
	finish_test("invalid fd (-1, unopened 1000) returns NULL", ok);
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
		finish_test("interleaved reads from two fds (bonus)", 0);
		return;
	}
	for (i = 0; i < 2; i++)
	{
		char want_a[64];
		char want_b[64];

		sprintf(want_a, "%s\\n", exp_a[i]);
		sprintf(want_b, "%s\\n", exp_b[i]);
		line = get_next_line(fa);
		if (!line || !(strlen(line) == strlen(exp_a[i]) + 1
				&& strncmp(line, exp_a[i], strlen(exp_a[i]))
					== 0
				&& line[strlen(line) - 1] == '\n'))
		{
			add_detail("✗ interleaved fds, case: fd A line %d",
				i + 1);
			add_detail("    expected: \"%s\"", want_a);
			add_detail("    got     : %s", line ? line : "NULL");
			ok = 0;
		}
		free(line);
		line = get_next_line(fb);
		if (!line || !(strlen(line) == strlen(exp_b[i]) + 1
				&& strncmp(line, exp_b[i], strlen(exp_b[i]))
					== 0
				&& line[strlen(line) - 1] == '\n'))
		{
			add_detail("✗ interleaved fds, case: fd B line %d",
				i + 1);
			add_detail("    expected: \"%s\"", want_b);
			add_detail("    got     : %s", line ? line : "NULL");
			ok = 0;
		}
		free(line);
	}
	line = get_next_line(fa);
	if (line != NULL)
	{
		add_detail("✗ interleaved fds, case: fd A after last line\n"
			"    expected: NULL\n    got     : \"%s\"", line);
		ok = 0;
		free(line);
	}
	close(fa);
	close(fb);
	finish_test("interleaved reads from two fds (bonus)", ok);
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

	/* 32MB file, 64 chars + '\n' per line */
	f = fopen(path, "w");
	if (!f)
	{
		finish_test("memory usage (32MB file, read-as-little)",
			0);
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
		finish_test("memory usage (32MB file, read-as-little)",
			0);
		return;
	}
	while ((line = get_next_line(fd)) != NULL && lines < 100000000)
	{
		if (strlen(line) != 65 && strlen(line) != 64)
		{
			bad_len++;
			if (bad_len <= 3)
				add_detail("✗ mem test, case: line %zu "
					"(length)", lines + 1);
			ok = 0;
		}
		free(line);
		lines++;
	}
	close(fd);
	if (bad_len > 3)
		add_detail("    ... %zu further length mismatches "
			"suppressed", bad_len - 3);
	if (lines == 0)
	{
		add_detail("✗ mem test, case: read loop\n"
			"    expected: lines read from the file\n"
			"    got     : 0 lines (first call returned NULL)");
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
	if (peak > (long)(2 * file_size))
	{
		add_detail("✗ mem test, case: peak memory\n"
			"    expected: peak RSS below %.0f MB "
			"(read little per call)\n"
			"    got     : %.1f MB — the whole file is likely "
			"being buffered",
			(double)(2 * file_size) / (1024.0 * 1024.0),
			(double)peak / (1024.0 * 1024.0));
		ok = 0;
	}
	{
		char info[160];

		snprintf(info, sizeof(info),
			"    info: read %zu lines, peak RSS %.1f MB",
			lines, (double)peak / (1024.0 * 1024.0));
		if (!ok)
			add_detail("%s", info);
		else
			printf("      (%s)\n", info + 11);
	}
	finish_test("memory usage (32MB file, read-as-little)", ok);
}

int main(int argc, char **argv)
{
	int bs = 42;

	if (argc >= 3)
		bs = atoi(argv[2]);
	(void)bs; /* the buffer size is set at compile time; argv keeps the
		     runner output readable */

	if (argc < 2)
	{
		printf("usage: %s [file|edge|mem|stdin] <buffer_size>\n",
			argv[0]);
		return (1);
	}

	g_index = 0;
	g_total = 0;
	g_passed = 0;
	g_failed = 0;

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

	print_details();
	suite_summary();
	return (g_failed == 0 ? 0 : 1);
}
"""
