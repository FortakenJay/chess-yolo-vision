#include <Arduino.h>
#include "esp_camera.h"
#include <WiFi.h>
#include <ESPmDNS.h>

// ===========================
// Select camera model in board_config.h
// ===========================
#include "board_config.h"

// ===========================
// WiFi mode
// ===========================
// Default: join the phone hotspot (wifi_config.h, gitignored; copy wifi_config.example.h).
// The laptop stays online (for the AI that words the coach) and reaches this camera and the e-paper
// display on the same network. The camera is then http://chesscam.local (or the IP printed below).
// If the hotspot can't be joined within 20 s, the ESP32 falls back to its own open hotspot
// "ChessCam" at http://192.168.4.1 (the old setup: the laptop has to join it and loses internet).
#if __has_include("wifi_config.h")
#include "wifi_config.h"
#define USE_AP_MODE false
#else
#define USE_AP_MODE true
const char *ssid = "";
const char *password = "";
#endif

// Hotspot the ESP32 creates (AP mode). Password must be 8+ characters,
// or NULL for an open network (no password).
const char *ap_ssid = "ChessCam";
const char *ap_password = NULL;

void startCameraServer();
void setupLedFlash();

void setup() {
  Serial.begin(115200);
  Serial.setDebugOutput(false);
  Serial.println();

  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  // 10 MHz halves the camera data rate; at 20 MHz the classic ESP32 starves WiFi (PSRAM and flash share a bus)
  config.xclk_freq_hz = 10000000;
  config.frame_size = FRAMESIZE_UXGA;
  config.pixel_format = PIXFORMAT_JPEG;  // for streaming
  //config.pixel_format = PIXFORMAT_RGB565; // for face detection/recognition
  config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
  config.fb_location = CAMERA_FB_IN_PSRAM;
  config.jpeg_quality = 12;
  config.fb_count = 1;

  // if PSRAM IC present, init with UXGA resolution and higher JPEG quality
  //                      for larger pre-allocated frame buffer.
  if (config.pixel_format == PIXFORMAT_JPEG) {
    if (psramFound()) {
      config.jpeg_quality = 10;
      config.fb_count = 2;
      config.grab_mode = CAMERA_GRAB_LATEST;  // snapshots must be fresh: the PC polls /capture
    } else {
      Serial.println("WARNING: no PSRAM found. Set Tools > PSRAM > Enabled, or WiFi may stop responding.");
      // Limit the frame size when PSRAM is not available
      config.frame_size = FRAMESIZE_SVGA;
      config.fb_location = CAMERA_FB_IN_DRAM;
    }
  } else {
    // Best option for face detection/recognition
    config.frame_size = FRAMESIZE_240X240;
#if CONFIG_IDF_TARGET_ESP32S3
    config.fb_count = 2;
#endif
  }

#if defined(CAMERA_MODEL_ESP_EYE)
  pinMode(13, INPUT_PULLUP);
  pinMode(14, INPUT_PULLUP);
#endif

  // camera init
  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed with error 0x%x", err);
    return;
  }

  sensor_t *s = esp_camera_sensor_get();
  // initial sensors are flipped vertically and colors are a bit saturated
  if (s->id.PID == OV3660_PID) {
    s->set_vflip(s, 1);        // flip it back
    s->set_brightness(s, 1);   // up the brightness just a bit
    s->set_saturation(s, -2);  // lower the saturation
  }
  // drop down frame size for higher initial frame rate
  if (config.pixel_format == PIXFORMAT_JPEG) {
    s->set_framesize(s, FRAMESIZE_QVGA);
  }

#if defined(CAMERA_MODEL_M5STACK_WIDE) || defined(CAMERA_MODEL_M5STACK_ESP32CAM)
  s->set_vflip(s, 1);
  s->set_hmirror(s, 1);
#endif

#if defined(CAMERA_MODEL_ESP32S3_EYE)
  s->set_vflip(s, 1);
#endif

// Setup LED FLash if LED pin is defined in camera_pins.h
#if defined(LED_GPIO_NUM)
  setupLedFlash();
#endif

  IPAddress ip;
  bool joined = false;
  if (!USE_AP_MODE) {
    WiFi.mode(WIFI_STA);
    WiFi.begin(ssid, password);
    WiFi.setSleep(false);
    Serial.printf("Joining '%s'", ssid);
    for (int i = 0; i < 40 && WiFi.status() != WL_CONNECTED; i++) {
      delay(500);
      Serial.print(".");
    }
    Serial.println();
    joined = WiFi.status() == WL_CONNECTED;
  }
  if (joined) {
    ip = WiFi.localIP();
    MDNS.begin("chesscam");  // http://chesscam.local
    MDNS.addService("http", "tcp", 80);
    Serial.printf("Joined '%s'; also reachable as chesscam.local\n", ssid);
  } else {
    if (!USE_AP_MODE) Serial.println("Couldn't join the hotspot; starting my own instead");
    WiFi.mode(WIFI_AP);
    WiFi.softAP(ap_ssid, ap_password);
    WiFi.setSleep(false);
    ip = WiFi.softAPIP();
    Serial.printf("Hotspot '%s' started (password '%s')\n", ap_ssid, ap_password ? ap_password : "none");
  }

  startCameraServer();

  Serial.print("Camera Ready! Use 'http://");
  Serial.print(ip);
  Serial.println("' to connect");
}

void loop() {
  // Everything is done in another task by the web server; just print a heartbeat
  Serial.printf("[alive] uptime %lus, clients %d, free heap %u, free psram %u\n",
                millis() / 1000, WiFi.softAPgetStationNum(), ESP.getFreeHeap(), ESP.getFreePsram());
  delay(5000);
}
