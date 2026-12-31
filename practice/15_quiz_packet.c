/* 15강 문제 풀이 실습: 보낸 쪽이 적은 길이를 믿지 않기
 *
 * 컴파일과 실행: gcc -g -fsanitize=address 15_quiz_packet.c -o packet   그리고 ./packet
 * 이름 길이 0~255와 받은 크기 0~256의 모든 조합을 넣어, 칸을 넘는 일이 없는지 검사합니다.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int handle_packet(const unsigned char *packet, int packet_size) {
    char camera_name[32];

    if (packet_size < 1) return 0;                               /* 길이 칸조차 없음 */
    int name_length = packet[0];
    if (name_length >= (int)sizeof camera_name) return 0;        /* 담을 칸: 최대 31글자 */
    if (name_length > packet_size - 1) return 0;                 /* 받은 데이터: 적힌 만큼 왔는가 */

    memcpy(camera_name, packet + 1, name_length);
    camera_name[name_length] = '\0';
    return 1;
}

int main(void) {
    int accepted = 0, rejected = 0;
    for (int length = 0; length <= 255; length++) {
        for (int size = 0; size <= 256; size++) {
            unsigned char *packet = malloc(size ? size : 1);     /* 딱 받은 만큼만 만든다 */
            memset(packet, 'A', size ? size : 1);
            if (size) packet[0] = (unsigned char)length;
            if (handle_packet(packet, size)) accepted++; else rejected++;
            free(packet);
        }
    }
    printf("받아들임 %d건, 거부 %d건, 칸을 넘은 일 없음\n", accepted, rejected);
    return 0;
}
