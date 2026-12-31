/* 15강 실습: 버퍼 오버플로 (정해진 칸을 넘겨 쓰면 옆 칸이 바뀐다)
 *
 * 취약한 모습 보기 : gcc -O0 15_buffer_overflow.c -o demo        그리고 ./demo
 * 검사 도구로 찾기 : gcc -g -fsanitize=address -DTOOL 15_buffer_overflow.c -o check   그리고 ./check
 *
 * 이 프로그램 안의 메모리만 바뀌며, 다른 프로그램에는 영향이 없습니다.
 */
#include <stdio.h>
#include <string.h>

struct Login {
    char name[8];              /* 이름을 적는 8칸 */
    unsigned char is_admin;    /* 바로 옆 칸: 0이면 일반 사용자, 0이 아니면 관리자 */
};

/* 취약: 입력이 끝날 때까지 계속 적는다 */
static void copy_bad(char *dst, const char *src) {
    while ((*dst++ = *src++) != '\0') { }
}

/* 안전: 칸 수를 먼저 확인하고, 넘치면 거부한다 */
static int copy_good(char *dst, size_t dst_size, const char *src) {
    size_t length = strlen(src);
    if (length >= dst_size) return 0;      /* 끝 표시 1칸이 더 필요하므로 >= */
    memcpy(dst, src, length + 1);
    return 1;
}

static void show(const char *title, const char *input) {
    struct Login bad = {"", 0}, good = {"", 0};
    copy_bad(bad.name, input);
    int ok = copy_good(good.name, sizeof good.name, input);
    printf("[%s] 입력 %zu글자\n", title, strlen(input));
    printf("  취약한 코드: is_admin = %d -> %s\n", bad.is_admin, bad.is_admin ? "관리자" : "일반 사용자");
    printf("  안전한 코드: is_admin = %d -> %s\n", good.is_admin, ok ? "일반 사용자" : "입력 거부");
}

int main(void) {
#ifdef TOOL
    char name[8];
    copy_bad(name, "AAAAAAAAAAAA");        /* 8칸에 12글자 */
    printf("%s\n", name);
#else
    show("정상 입력", "kim");
    show("긴 입력", "AAAAAAAAA");          /* 9글자: 마지막 A가 옆 칸으로 넘어간다 */
#endif
    return 0;
}
