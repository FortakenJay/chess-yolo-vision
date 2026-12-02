# _firmware

Globs: `firmware/**`

Two Arduino sketches. Neither is compiled in CI; changes must be flashed and checked on the boards.

## CameraWebServer (Freenove ESP32-WROVER CAM, OV2640)

Espressif's example with changes: pins by board type (`board_config.h`), joins the hotspot in
`wifi_config.h` (git-ignored; copy `wifi_config.example.h`) and announces `chesscam.local` via mDNS;
after 20 s without it, falls back to its own open AP `ChessCam` at `192.168.4.1`. XCLK 10 MHz.
Heartbeat line every 5 s. Arduino: board **ESP32 Wrover Module**, PSRAM **Enabled**, partition
**Huge APP**. Orientation is set by the PC over `/control`, not here.

Endpoints the PC uses: `/capture` (default), `:81/stream`, `/control?var=&val=`, `/status`.

## EinkCoach (Waveshare 7.5" V2 on the Waveshare ESP32 Driver Board)

Needs `config.h` (git-ignored; copy `config.example.h`): Wi-Fi, `COACH_HOST`, `COACH_PORT`,
`POLL_MS`, `FULL_REFRESH_EVERY`. Library GxEPD2. Pins fixed by the driver board: BUSY 25, RST 26,
DC 27, CS 15, CLK 13, DIN 14. Polls `GET /display/version`; on change downloads `GET /display.bmp`
(1-bit, 800×480, 62-byte header, bottom-up rows of 100 bytes) and copies rows to the panel.

## Rules

- Never commit `config.h` or `wifi_config.h`.
- The e-paper firmware stays dumb: layout belongs in `coach/display.py`.
- If the BMP format changes, change `to_bmp` and the sketch together.
