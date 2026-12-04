/* Made-up example used to show the skill. It is not a real product. */
#include <stdbool.h>
#include <stdint.h>

#define WIFI_PASSWORD "example-only"
#define LIMIT 50

extern void board_init(void);
extern bool sensor_read(uint16_t *value);
extern void led_set(bool on);
extern void delay_ms(uint32_t ms);

static uint8_t fail_count;

static void report(uint16_t value)
{
    led_set(value > LIMIT);
}

int main(void)
{
    board_init();

    while (1) {
        uint16_t value = 0;
        if (!sensor_read(&value)) {
            fail_count++;
            delay_ms(100);
            continue;
        }
        fail_count = 0;
        report(value);
        delay_ms(1000);
    }
}
