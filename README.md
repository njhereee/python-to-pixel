# PyPixel Studio — Python to Pixel Art Website

Website interaktif untuk menulis kode Python di **Box 1** dan melihat hasilnya sebagai gambar pixel di **Box 2**, lengkap dengan pilihan ukuran `8×8` sampai `500×500` (termasuk ukuran acak seperti `50×100`), warna lengkap, panduan pemakaian, dan export **PNG**.

## Cara Menjalankan di VS Code / Terminal

1. Buka folder `D:\Python to pixel` di VS Code.
2. Jalankan perintah berikut di terminal:
   ```bash
   python server.py --open
   ```
   Atau klik dua kali file `start.bat`.
3. Buka browser ke `http://127.0.0.1:8000`.

## Struktur File

- `server.py` — Web server Python 3 (tanpa instalasi library tambahan) untuk menjalankan kode dan export PNG.
- `pypixel_runtime.py` — Runtime Python untuk menggambar piksel (`set_pixel`, `fill`, `draw_rect`, `draw_circle`, `draw_line`, `draw_sprite`, `canvas[y][x]`, `hsv`, `hsl`, `rgb`, `rgba`, `lerp_color`, 140+ nama warna).
- `png_encoder.py` — Encoder PNG murni Python dengan pembesaran *nearest-neighbor* yang tajam.
- `static/` — Tampilan website (`index.html`, `styles.css`, `app.js`).
- `tests/test_studio.py` — Pengujian otomatis runtime, encoder PNG, dan endpoint HTTP.
