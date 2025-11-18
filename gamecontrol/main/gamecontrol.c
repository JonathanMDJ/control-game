#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/touch_pad.h"
#include "esp_err.h"
#include "esp_log.h"

#define TOUCH_PIN      TOUCH_PAD_NUM4   // T4 = GPIO13
#define TOUCH_THRESHOLD_PERCENT  80

static const char *TAG = "TouchControl";
static uint16_t touch_base_value = 0;
static uint16_t touch_threshold = 0;

// Función para leer el touch pad filtrado
static bool is_touched() {
    uint16_t value;
    touch_pad_read_filtered(TOUCH_PIN, &value);
    return (value < touch_threshold);
}

void app_main(void)
{
    // Inicializar touch pad
    ESP_LOGI(TAG, "Inicializando touch pad...");
    ESP_ERROR_CHECK(touch_pad_init());
    ESP_ERROR_CHECK(touch_pad_config(TOUCH_PIN, 0));
    touch_pad_filter_start(10);

    // Calibración
    ESP_LOGI(TAG, "Calibrando touch pad...");
    uint32_t sum = 0;
    uint16_t value;
    for (int i = 0; i < 10; i++) {
        touch_pad_read_filtered(TOUCH_PIN, &value);
        sum += value;
        vTaskDelay(pdMS_TO_TICKS(100));
    }
    touch_base_value = sum / 10;
    touch_threshold = (touch_base_value * TOUCH_THRESHOLD_PERCENT) / 100;
    ESP_LOGI(TAG, "Valor base: %d | Umbral: %d", touch_base_value, touch_threshold);

    bool last_touch = false;

    while (1) {
        bool touch = is_touched();

        // Detecta **flanco descendente** (inicio del toque)
        if (touch && !last_touch) {
            printf("TOUCH\n");  // envía señal por USB/Serial
        }

        last_touch = touch;
        vTaskDelay(pdMS_TO_TICKS(20));
    }
}
