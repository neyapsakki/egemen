/* Egemen Telefon Köprüsü — ESP32 (WROOM-32), telefona sıradan bir «araç kiti / kulaklık» gibi Bluetooth'la bağlanır (HFP).
 * Görüşmenin sesi USB kablosundan bilgisayara, bilgisayarın sesi telefona gider. Wi-Fi yok, şifre yok; kart yalnız ses taşır, karar vermez.
 *
 * Çerçeve (iki yönde aynı): A5 5A | tür | uzunluk (2, küçük uçlu) | gövde | özet (tür + uzunluk + gövde toplamı, 1 bayt)
 *   karttan : S ses (16 bit, tek kanal) · D durum yazısı («bagli 1», «hat 8000», «gorusme 1», «kurulum 2», «calan», «arayan 0532…», «hazir», «eski N»)
 *   bilgisayardan : S ses · K komut («ara 0532…», «ac», «kapat», «eslestir», «durum»)
 */
#include <stdio.h>
#include <string.h>
#include "driver/uart.h"
#include "esp_bt.h"
#include "esp_bt_device.h"
#include "esp_bt_main.h"
#include "esp_gap_bt_api.h"
#include "esp_hf_client_api.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/ringbuf.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
#include "nvs.h"
#include "nvs_flash.h"

#define KAPI UART_NUM_0
#define HIZ 921600
#define EN_BUYUK 1024

static RingbufHandle_t s_giden;      /* bilgisayardan gelen ses → telefona */
static RingbufHandle_t s_gelen;      /* telefondan gelen ses → bilgisayara (Bluetooth görevini bekletmemek için) */
static SemaphoreHandle_t s_yaz;
static esp_bd_addr_t s_telefon;
static volatile bool s_var, s_bagli, s_ses;
static volatile uint32_t s_dusen;
static volatile int64_t s_esle_son;      /* eşleşme yalnız «eslestir» komutundan sonraki 2 dakikada kabul edilir */

static void cerceve(uint8_t tur, const uint8_t *v, uint16_t n)
{
    uint8_t b[5] = {0xA5, 0x5A, tur, n & 0xFF, n >> 8}, oz = tur + b[3] + b[4];
    for (uint16_t i = 0; i < n; i++) oz += v[i];
    xSemaphoreTake(s_yaz, portMAX_DELAY);
    uart_write_bytes(KAPI, b, 5);
    if (n) uart_write_bytes(KAPI, v, n);
    uart_write_bytes(KAPI, &oz, 1);
    xSemaphoreGive(s_yaz);
}

static void durum(const char *bicim, ...)
{
    char m[96];
    va_list a;
    va_start(a, bicim);
    int n = vsnprintf(m, sizeof m, bicim, a);
    va_end(a);
    if (n > 0) cerceve('D', (uint8_t *)m, n < (int)sizeof m ? n : (int)sizeof m - 1);
}

/* ---- ses: Bluetooth görevinden çağrılır, hiç beklemez */
static void ses_geldi(const uint8_t *b, uint32_t n)
{
    if (xRingbufferSend(s_gelen, b, n, 0) != pdTRUE) s_dusen++;
    esp_hf_client_outgoing_data_ready();
}
static uint32_t ses_iste(uint8_t *b, uint32_t n)
{
    size_t al = 0, top = 0;
    while (top < n) {
        uint8_t *p = xRingbufferReceiveUpTo(s_giden, &al, 0, n - top);
        if (!p) break;
        memcpy(b + top, p, al);
        vRingbufferReturnItem(s_giden, p);
        top += al;
    }
    if (top < n) memset(b + top, 0, n - top);      /* söz bitti: sessizlik */
    return n;
}
static void ses_gorevi(void *x)
{
    for (;;) {
        size_t n = 0;
        uint8_t *p = xRingbufferReceiveUpTo(s_gelen, &n, portMAX_DELAY, 480);
        if (p) { cerceve('S', p, n); vRingbufferReturnItem(s_gelen, p); }
    }
}

static void telefonu_yaz(const uint8_t *b)
{
    nvs_handle_t h;
    memcpy(s_telefon, b, 6);
    s_var = true;
    if (nvs_open("kopru", NVS_READWRITE, &h) == ESP_OK) { nvs_set_blob(h, "tel", b, 6); nvs_commit(h); nvs_close(h); }
}

static void hf(esp_hf_client_cb_event_t o, esp_hf_client_cb_param_t *p)
{
    switch (o) {
    case ESP_HF_CLIENT_CONNECTION_STATE_EVT:
        s_bagli = p->conn_stat.state == ESP_HF_CLIENT_CONNECTION_STATE_SLC_CONNECTED;
        if (s_bagli) { telefonu_yaz(p->conn_stat.remote_bda); esp_bt_gap_set_scan_mode(ESP_BT_CONNECTABLE, ESP_BT_NON_DISCOVERABLE); }
        durum("bagli %d", s_bagli);
        break;
    case ESP_HF_CLIENT_AUDIO_STATE_EVT:
        s_ses = p->audio_stat.state == ESP_HF_CLIENT_AUDIO_STATE_CONNECTED || p->audio_stat.state == ESP_HF_CLIENT_AUDIO_STATE_CONNECTED_MSBC;
        durum("hat %d", !s_ses ? 0 : p->audio_stat.state == ESP_HF_CLIENT_AUDIO_STATE_CONNECTED_MSBC ? 16000 : 8000);
        if (s_ses) esp_hf_client_register_data_callback(ses_geldi, ses_iste);
        break;
    case ESP_HF_CLIENT_CIND_CALL_EVT: durum("gorusme %d", (int)p->call.status); break;
    case ESP_HF_CLIENT_CIND_CALL_SETUP_EVT: durum("kurulum %d", (int)p->call_setup.status); break;
    case ESP_HF_CLIENT_CLIP_EVT: durum("arayan %s", p->clip.number ? p->clip.number : "?"); break;
    case ESP_HF_CLIENT_RING_IND_EVT: durum("calan"); break;
    case ESP_HF_CLIENT_AT_RESPONSE_EVT:
        if (p->at_response.code != ESP_HF_AT_RESPONSE_CODE_OK) durum("reddedildi %d", (int)p->at_response.code);
        break;
    default: break;
    }
}

static void gap(esp_bt_gap_cb_event_t o, esp_bt_gap_cb_param_t *p)
{
    if (o == ESP_BT_GAP_CFM_REQ_EVT) esp_bt_gap_ssp_confirm_reply(p->cfm_req.bda, esp_timer_get_time() < s_esle_son);
    if (o == ESP_BT_GAP_AUTH_CMPL_EVT) durum("eslesme %d", p->auth_cmpl.stat == ESP_BT_STATUS_SUCCESS);
}

static void komut(char *m)
{
    if (!strncmp(m, "ara ", 4)) {
        for (char *c = m + 4; *c; c++) if (!strchr("0123456789+*#", *c)) { durum("hata numara"); return; }
        esp_err_t h = s_bagli ? esp_hf_client_dial(m + 4) : ESP_FAIL;
        if (h != ESP_OK) durum("hata ara");
    } else if (!strcmp(m, "ac")) esp_hf_client_answer_call();
    else if (!strcmp(m, "kapat")) esp_hf_client_reject_call();
    else if (!strcmp(m, "hat")) esp_hf_client_connect_audio(s_telefon);
    else if (!strcmp(m, "eslestir")) { s_esle_son = esp_timer_get_time() + 120000000LL; esp_bt_gap_set_scan_mode(ESP_BT_CONNECTABLE, ESP_BT_GENERAL_DISCOVERABLE); durum("gorunur 1"); }
    else if (!strcmp(m, "durum")) durum("hazir bagli=%d hat=%d dusen=%lu", s_bagli, s_ses, (unsigned long)s_dusen);
    else durum("hata komut");
}

static void okuma_gorevi(void *x)
{
    static uint8_t g[EN_BUYUK + 1], t[512];
    int asama = 0;
    uint16_t n = 0, i = 0;
    uint8_t tur = 0, oz = 0;
    for (;;) {
        int k = uart_read_bytes(KAPI, t, sizeof t, pdMS_TO_TICKS(5));
        for (int j = 0; j < k; j++) {
            uint8_t c = t[j];
            switch (asama) {
            case 0: asama = c == 0xA5 ? 1 : 0; break;
            case 1: asama = c == 0x5A ? 2 : c == 0xA5 ? 1 : 0; break;
            case 2: tur = oz = c; asama = 3; break;
            case 3: n = c; oz += c; asama = 4; break;
            case 4: n |= c << 8; oz += c; i = 0; asama = n > EN_BUYUK ? 0 : n ? 5 : 6; break;
            case 5: g[i++] = c; oz += c; if (i == n) asama = 6; break;
            case 6:
                asama = 0;
                if (c != oz) break;      /* bozuk çerçeve atılır */
                if (tur == 'S') { if (s_ses) xRingbufferSend(s_giden, g, n, 0); }
                else if (tur == 'K') { g[n] = 0; komut((char *)g); }
                else if (tur == 'B') { size_t a; uint8_t *p; while ((p = xRingbufferReceiveUpTo(s_giden, &a, 0, 4096))) vRingbufferReturnItem(s_giden, p); }      /* sözü kes */
                break;
            }
        }
    }
}

void app_main(void)
{
    if (nvs_flash_init() != ESP_OK) { nvs_flash_erase(); nvs_flash_init(); }
    uart_config_t u = {.baud_rate = HIZ, .data_bits = UART_DATA_8_BITS, .parity = UART_PARITY_DISABLE, .stop_bits = UART_STOP_BITS_1, .flow_ctrl = UART_HW_FLOWCTRL_DISABLE, .source_clk = UART_SCLK_DEFAULT};
    uart_driver_install(KAPI, 8192, 8192, 0, NULL, 0);
    uart_param_config(KAPI, &u);
    s_yaz = xSemaphoreCreateMutex();
    s_giden = xRingbufferCreate(24000, RINGBUF_TYPE_BYTEBUF);
    s_gelen = xRingbufferCreate(12000, RINGBUF_TYPE_BYTEBUF);

    esp_bt_controller_mem_release(ESP_BT_MODE_BLE);
    esp_bt_controller_config_t c = BT_CONTROLLER_INIT_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_bt_controller_init(&c));
    ESP_ERROR_CHECK(esp_bt_controller_enable(ESP_BT_MODE_CLASSIC_BT));
    ESP_ERROR_CHECK(esp_bluedroid_init());
    ESP_ERROR_CHECK(esp_bluedroid_enable());
    esp_bt_gap_set_device_name("Egemen Kopru");
    esp_bt_cod_t cod = {.major = ESP_BT_COD_MAJOR_DEV_AV, .minor = 0x08, .service = ESP_BT_COD_SRVC_AUDIO};      /* araç kiti (hands-free) */
    esp_bt_gap_set_cod(cod, ESP_BT_SET_COD_ALL);
    esp_bt_gap_register_callback(gap);
    esp_bt_io_cap_t io = ESP_BT_IO_CAP_NONE;
    esp_bt_gap_set_security_param(ESP_BT_SP_IOCAP_MODE, &io, sizeof io);
    esp_hf_client_register_callback(hf);
    esp_hf_client_init();
    esp_bt_gap_set_scan_mode(ESP_BT_CONNECTABLE, ESP_BT_NON_DISCOVERABLE);

    xTaskCreatePinnedToCore(okuma_gorevi, "oku", 4096, NULL, 12, NULL, 1);
    xTaskCreatePinnedToCore(ses_gorevi, "ses", 4096, NULL, 11, NULL, 1);

    nvs_handle_t h;
    size_t n = 6;
    if (nvs_open("kopru", NVS_READONLY, &h) == ESP_OK) { s_var = nvs_get_blob(h, "tel", s_telefon, &n) == ESP_OK; nvs_close(h); }
    durum("hazir bagli=0 hat=0 dusen=0");
    for (;;) {      /* telefon menzile girince kendisi bağlanır */
        if (s_esle_son && esp_timer_get_time() > s_esle_son) { s_esle_son = 0; esp_bt_gap_set_scan_mode(ESP_BT_CONNECTABLE, ESP_BT_NON_DISCOVERABLE); }
        if (s_var && !s_bagli && !s_esle_son) esp_hf_client_connect(s_telefon);
        vTaskDelay(pdMS_TO_TICKS(15000));
    }
}
