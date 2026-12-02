# _firmware

Globs: `firmware/**`

One Arduino sketch. It is not compiled in CI; changes must be flashed and checked on the board.

## CameraWebServer (Freenove ESP32-WROVER CAM, OV2640)

Espressif's example with changes: pins by board type (`board_config.h`); starts its own open AP
`ChessCam` at `192.168.4.1`; when a `wifi_config.h` exists (git-ignored; copy
`wifi_config.example.h`) it joins that network instead, announces `chesscam.local` via mDNS, and
falls back to the AP after 20 s. XCLK 10 MHz. Heartbeat line every 5 s. Arduino: board **ESP32 Wrover
Module**, PSRAM **Enabled**, partition **Huge APP**. Orientation is set by the PC over `/control`.

Endpoints the PC uses: `/capture` (default), `:81/stream`, `/control?var=&val=`, `/status`.

## Rules

- Never commit `wifi_config.h`.
