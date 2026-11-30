(() => {
  "use strict";

  const MIN_SIZE = 8;
  const MAX_SIZE = 500;
  const MAX_EXPORT_DIM = 4000;

  const EXAMPLES = {
    heart: {
      w: 16,
      h: 16,
      code: `# Hati Pixel 16x16 dengan draw_sprite()
sprite = [
    "................",
    "..rrrr....rrrr..",
    ".rRRRRr..rRRRRr.",
    "rRRwwRRrrRRRRRRr",
    "rRwRRRRRRRRRRRRr",
    "rRRRRRRRRRRRRRRr",
    "rRRRRRRRRRRRRRRr",
    ".rRRRRRRRRRRRRr.",
    "..rRRRRRRRRRRr..",
    "...rRRRRRRRRr...",
    "....rRRRRRRr....",
    ".....rRRRRr.....",
    "......rRRr......",
    ".......rr.......",
    "................",
    "................",
]

palet = {
    "r": "#9e002b",
    "R": "#ff2a5f",
    "w": "#ffd6e0",
}

fill("#101726")
draw_sprite(sprite, palet, x=0, y=0)
print("Berhasil menggambar Hati Pixel!", WIDTH, "x", HEIGHT)`
    },
    sunset: {
      w: 50,
      h: 100,
      code: `# Contoh Ukuran Acak / Persegi Panjang: 50x100
# Pemandangan Sunset di Pantai

for y in range(HEIGHT):
    t = y / (HEIGHT - 1)
    if y < HEIGHT * 0.62:
        # Gradasi langit senja (ungu -> oranye -> kuning)
        sky_t = y / (HEIGHT * 0.62)
        if sky_t < 0.5:
            col = lerp_color("#1e1b4b", "#be185d", sky_t * 2)
        else:
            col = lerp_color("#be185d", "#fb923c", (sky_t - 0.5) * 2)
        for x in range(WIDTH):
            set_pixel(x, y, col)
    elif y < HEIGHT * 0.85:
        # Lautan dengan pantulan cahaya matahari
        sea_t = (y - HEIGHT * 0.62) / (HEIGHT * 0.23)
        base_sea = lerp_color("#0369a1", "#0f172a", sea_t)
        for x in range(WIDTH):
            dist_center = abs(x - WIDTH // 2)
            wave = math.sin(y * 0.9 + x * 0.3)
            if dist_center < 5 + wave * 2:
                set_pixel(x, y, lerp_color("#fde047", "#f97316", sea_t))
            else:
                set_pixel(x, y, base_sea)
    else:
        # Pasir pantai
        sand = lerp_color("#d97706", "#78350f", (y - HEIGHT * 0.85) / (HEIGHT * 0.15))
        for x in range(WIDTH):
            set_pixel(x, y, sand)

# Matahari di cakrawala
draw_circle(WIDTH // 2, int(HEIGHT * 0.58), 9, "#fde047")
draw_circle(WIDTH // 2, int(HEIGHT * 0.58), 6, "#fef9c3")

# Bintang kecil di langit atas
random.seed(42)
for _ in range(18):
    sx = random.randint(2, WIDTH - 3)
    sy = random.randint(2, int(HEIGHT * 0.35))
    set_pixel(sx, sy, "#fef08a")

print(f"Sunset {WIDTH}x{HEIGHT} selesai!")`
    },
    invader: {
      w: 16,
      h: 16,
      code: `# Retro Space Invader (16x16)
fill("#090d16")

pola = [
    "...g......g...",
    "....g....g....",
    "...gggggggg...",
    "..gg.gggg.gg..",
    ".gggggggggggg.",
    ".g.gggggggg.g.",
    ".g.g......g.g.",
    "...gg....gg...",
]

draw_sprite(pola, {"g": "#22c55e"}, x=1, y=4)

# Efek tembakan laser neon
draw_line(7, 1, 7, 3, "#38bdf8")
draw_line(8, 1, 8, 3, "#38bdf8")
set_pixel(2, 2, "#facc15")
set_pixel(13, 13, "#f472b6")`
    },
    rainbow: {
      w: 128,
      h: 128,
      code: `# Spiral Pelangi HSV (128x128)
cx, cy = WIDTH / 2, HEIGHT / 2
max_r = math.hypot(cx, cy)

for y in range(HEIGHT):
    for x in range(WIDTH):
        dx = x - cx
        dy = y - cy
        dist = math.hypot(dx, dy)
        angle = math.degrees(math.atan2(dy, dx))
        hue = (angle + dist * 3.2) % 360
        val = 0.25 + 0.75 * (1.0 - dist / max_r)
        canvas[y][x] = hsv(hue, 0.95, min(1.0, val + 0.2))`
    },
    mandelbrot: {
      w: 256,
      h: 256,
      code: `# Fraktal Mandelbrot (256x256)
max_iter = 36

for py in range(HEIGHT):
    y0 = (py / HEIGHT) * 2.6 - 1.3
    for px in range(WIDTH):
        x0 = (px / WIDTH) * 3.2 - 2.2
        x = 0.0
        y = 0.0
        it = 0
        while x * x + y * y <= 4.0 and it < max_iter:
            xtemp = x * x - y * y + x0
            y = 2.0 * x * y + y0
            x = xtemp
            it += 1
        if it == max_iter:
            set_pixel(px, py, "#05070d")
        else:
            hue = (it * 11 + 200) % 360
            set_pixel(px, py, hsv(hue, 0.85, 0.95))`
    },
    checker: {
      w: 500,
      h: 500,
      code: `# Kanvas Maksimal 500x500: Pola Gradien Geometris
tile = 25
for y in range(HEIGHT):
    ty = y // tile
    for x in range(WIDTH):
        tx = x // tile
        hue = ((x + y) / (WIDTH + HEIGHT)) * 360
        if (tx + ty) % 2 == 0:
            set_pixel(x, y, hsv(hue, 0.85, 0.95))
        else:
            set_pixel(x, y, hsv((hue + 180) % 360, 0.65, 0.35))

draw_circle(WIDTH // 2, HEIGHT // 2, 75, "#ffffff", filled=False)
draw_circle(WIDTH // 2, HEIGHT // 2, 74, "#ffffff", filled=False)
print("Kanvas maksimal 500x500 berhasil dirender!")`
    },
    blank: {
      w: 32,
      h: 32,
      code: `# Kanvas Kosong — Tulis kode Python Anda di sini!
# Ukuran saat ini: WIDTH x HEIGHT

fill("#111827")
draw_rect(4, 4, WIDTH - 8, HEIGHT - 8, "#38bdf8", filled=False)
draw_circle(WIDTH // 2, HEIGHT // 2, min(WIDTH, HEIGHT) // 4, "#f43f5e")`
    }
  };

  const PALETTE_COLORS = [
    "#000000", "#1d2b53", "#7e2553", "#008751",
    "#ab5236", "#5f574f", "#c2c3c7", "#fff1e8",
    "#ff004d", "#ffa300", "#ffec27", "#00e436",
    "#29adff", "#83769c", "#ff77a8", "#ffccaa",
    "#1a1c2c", "#5d275d", "#b13e53", "#ef7d57",
    "#ffcd75", "#a7f070", "#38b764", "#257179",
    "#29366f", "#3b5dc9", "#41a6f6", "#73eff7"
  ];

  // DOM References
  const inputWidth = document.getElementById("inputWidth");
  const inputHeight = document.getElementById("inputHeight");
  const btnSwapSize = document.getElementById("btnSwapSize");
  const btnRandomSize = document.getElementById("btnRandomSize");
  const presetChips = Array.from(document.querySelectorAll(".preset-chip"));

  const exampleSelect = document.getElementById("exampleSelect");
  const btnClearCode = document.getElementById("btnClearCode");
  const btnRunTop = document.getElementById("btnRunTop");
  const btnRunBox = document.getElementById("btnRunBox");

  const colorPicker = document.getElementById("colorPicker");
  const alphaSlider = document.getElementById("alphaSlider");
  const alphaValue = document.getElementById("alphaValue");
  const btnInsertHex = document.getElementById("btnInsertHex");
  const btnInsertRgb = document.getElementById("btnInsertRgb");
  const paletteSwatches = document.getElementById("paletteSwatches");

  const codeEditor = document.getElementById("codeEditor");
  const lineNumbers = document.getElementById("lineNumbers");
  const consoleOutput = document.getElementById("consoleOutput");
  const execStatus = document.getElementById("execStatus");

  const dimBadge = document.getElementById("dimBadge");
  const zoomSelect = document.getElementById("zoomSelect");
  const btnGridToggle = document.getElementById("btnGridToggle");
  const bgSelect = document.getElementById("bgSelect");
  const previewViewport = document.getElementById("previewViewport");
  const canvasStage = document.getElementById("canvasStage");
  const pixelCanvas = document.getElementById("pixelCanvas");
  const gridCanvas = document.getElementById("gridCanvas");
  const pixelInspector = document.getElementById("pixelInspector");
  const renderStats = document.getElementById("renderStats");

  const exportFilename = document.getElementById("exportFilename");
  const exportScale = document.getElementById("exportScale");
  const btnDownloadPng = document.getElementById("btnDownloadPng");

  const guideTabs = Array.from(document.querySelectorAll(".guide-tab"));
  const tabPanes = Array.from(document.querySelectorAll(".tab-pane"));

  // State
  let currentWidth = 16;
  let currentHeight = 16;
  let lastRgbaB64 = "";
  let lastRgbaBytes = new Uint8ClampedArray(16 * 16 * 4);
  let showGrid = true;
  let filenameManuallyEdited = false;

  function clampSize(val) {
    const n = parseInt(val, 10);
    if (Number.isNaN(n)) return MIN_SIZE;
    return Math.max(MIN_SIZE, Math.min(MAX_SIZE, n));
  }

  function updateLineNumbers() {
    const lines = codeEditor.value.split("\n").length;
    let text = "";
    for (let i = 1; i <= lines; i++) {
      text += i + (i < lines ? "\n" : "");
    }
    lineNumbers.textContent = text;
    lineNumbers.scrollTop = codeEditor.scrollTop;
  }

  function insertAtCursor(snippet) {
    const start = codeEditor.selectionStart;
    const end = codeEditor.selectionEnd;
    const val = codeEditor.value;
    codeEditor.value = val.slice(0, start) + snippet + val.slice(end);
    const nextPos = start + snippet.length;
    codeEditor.setSelectionRange(nextPos, nextPos);
    codeEditor.focus();
    updateLineNumbers();
  }

  function hexToRgb(hex) {
    const clean = hex.replace("#", "");
    return [
      parseInt(clean.slice(0, 2), 16),
      parseInt(clean.slice(2, 4), 16),
      parseInt(clean.slice(4, 6), 16)
    ];
  }

  function updateColorButtons() {
    const hex = colorPicker.value.toLowerCase();
    const alpha = parseInt(alphaSlider.value, 10);
    alphaValue.textContent = String(alpha);
    const [r, g, b] = hexToRgb(hex);

    if (alpha < 255) {
      const aHex = alpha.toString(16).padStart(2, "0");
      btnInsertHex.textContent = `+ "${hex}${aHex}"`;
      btnInsertRgb.textContent = `+ (${r}, ${g}, ${b}, ${alpha})`;
    } else {
      btnInsertHex.textContent = `+ "${hex}"`;
      btnInsertRgb.textContent = `+ (${r}, ${g}, ${b})`;
    }
  }

  function buildPaletteSwatches() {
    paletteSwatches.innerHTML = "";
    for (const hex of PALETTE_COLORS) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "swatch";
      btn.style.background = hex;
      btn.title = `${hex} — Klik: pilih warna | Klik 2x: sisipkan ke kode`;
      btn.addEventListener("click", () => {
        colorPicker.value = hex;
        alphaSlider.value = "255";
        updateColorButtons();
      });
      btn.addEventListener("dblclick", () => {
        colorPicker.value = hex;
        alphaSlider.value = "255";
        updateColorButtons();
        insertAtCursor(`"${hex}"`);
      });
      paletteSwatches.appendChild(btn);
    }
  }

  function syncSizeUI(w, h) {
    currentWidth = clampSize(w);
    currentHeight = clampSize(h);
    inputWidth.value = String(currentWidth);
    inputHeight.value = String(currentHeight);
    dimBadge.textContent = `${currentWidth} × ${currentHeight} px`;

    if (!filenameManuallyEdited) {
      exportFilename.value = `pixel-art-${currentWidth}x${currentHeight}.png`;
    }

    for (const chip of presetChips) {
      const cw = parseInt(chip.dataset.w, 10);
      const ch = parseInt(chip.dataset.h, 10);
      chip.classList.toggle("active", cw === currentWidth && ch === currentHeight);
    }

    // Ensure export scale doesn't exceed MAX_EXPORT_DIM
    const maxDim = Math.max(currentWidth, currentHeight);
    for (const opt of exportScale.options) {
      const sc = parseInt(opt.value, 10);
      const allowed = maxDim * sc <= MAX_EXPORT_DIM;
      opt.disabled = !allowed;
    }
    if (exportScale.selectedOptions[0]?.disabled) {
      exportScale.value = "1";
    }
  }

  function computeDisplayDimensions() {
    const mode = zoomSelect.value;
    if (mode !== "fit") {
      const z = parseInt(mode, 10);
      return {
        dispW: currentWidth * z,
        dispH: currentHeight * z,
        pixelSize: z
      };
    }

    const padW = Math.max(220, previewViewport.clientWidth - 40);
    const padH = Math.max(220, previewViewport.clientHeight - 40);
    const scale = Math.min(padW / currentWidth, padH / currentHeight);
    // Keep integer scale when enlarging small pixel art for crisp alignment
    const crispScale = scale >= 1 ? Math.max(1, Math.floor(scale)) : scale;
    return {
      dispW: Math.max(1, Math.round(currentWidth * crispScale)),
      dispH: Math.max(1, Math.round(currentHeight * crispScale)),
      pixelSize: crispScale
    };
  }

  function updateCanvasDisplay() {
    const { dispW, dispH, pixelSize } = computeDisplayDimensions();
    pixelCanvas.style.width = `${dispW}px`;
    pixelCanvas.style.height = `${dispH}px`;
    canvasStage.style.width = `${dispW}px`;
    canvasStage.style.height = `${dispH}px`;

    gridCanvas.width = dispW;
    gridCanvas.height = dispH;
    gridCanvas.style.width = `${dispW}px`;
    gridCanvas.style.height = `${dispH}px`;

    const gctx = gridCanvas.getContext("2d");
    gctx.clearRect(0, 0, dispW, dispH);

    if (showGrid && pixelSize >= 4) {
      gctx.strokeStyle = "rgba(255, 255, 255, 0.16)";
      gctx.lineWidth = 1;
      gctx.beginPath();
      for (let x = 1; x < currentWidth; x++) {
        const px = Math.round((x / currentWidth) * dispW) + 0.5;
        gctx.moveTo(px, 0);
        gctx.lineTo(px, dispH);
      }
      for (let y = 1; y < currentHeight; y++) {
        const py = Math.round((y / currentHeight) * dispH) + 0.5;
        gctx.moveTo(0, py);
        gctx.lineTo(dispW, py);
      }
      gctx.stroke();
    }
  }

  function renderBytesToCanvas(width, height, rgbaBytes) {
    pixelCanvas.width = width;
    pixelCanvas.height = height;
    const ctx = pixelCanvas.getContext("2d");
    const imgData = new ImageData(rgbaBytes, width, height);
    ctx.putImageData(imgData, 0, 0);
    lastRgbaBytes = rgbaBytes;
    updateCanvasDisplay();
  }

  function decodeBase64ToBytes(b64) {
    const bin = atob(b64);
    const bytes = new Uint8ClampedArray(bin.length);
    for (let i = 0; i < bin.length; i++) {
      bytes[i] = bin.charCodeAt(i);
    }
    return bytes;
  }

  function setStatus(type, text) {
    execStatus.className = "status-pill";
    if (type === "ok") execStatus.classList.add("status-ok");
    else if (type === "err") execStatus.classList.add("status-err");
    else if (type === "busy") execStatus.classList.add("status-busy");
    else execStatus.classList.add("status-idle");
    execStatus.textContent = text;
  }

  async function runCode() {
    const w = clampSize(inputWidth.value);
    const h = clampSize(inputHeight.value);
    syncSizeUI(w, h);

    setStatus("busy", "Menjalankan...");
    consoleOutput.classList.remove("is-error");

    try {
      const resp = await fetch("/api/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          code: codeEditor.value,
          width: w,
          height: h
        })
      });

      const data = await resp.json();
      if (!data.ok) {
        setStatus("err", "Error");
        consoleOutput.classList.add("is-error");
        consoleOutput.textContent =
          (data.stdout ? data.stdout + "\n" : "") + (data.error || "Terjadi kesalahan.");
        return;
      }

      lastRgbaB64 = data.rgba_b64;
      const rgbaBytes = decodeBase64ToBytes(data.rgba_b64);
      renderBytesToCanvas(data.width, data.height, rgbaBytes);

      const ms = data.elapsed_ms != null ? ` (${data.elapsed_ms} ms)` : "";
      setStatus("ok", `Selesai${ms}`);
      renderStats.textContent = `Piksel terisi: ${data.filled_pixels.toLocaleString("id-ID")} / ${data.total_pixels.toLocaleString("id-ID")}`;

      if (data.stdout && data.stdout.trim()) {
        consoleOutput.textContent = data.stdout.trim();
      } else {
        consoleOutput.textContent = `Render ${data.width}×${data.height} piksel berhasil${ms}. Siap di-download sebagai PNG!`;
      }
    } catch (err) {
      setStatus("err", "Gagal Terhubung");
      consoleOutput.classList.add("is-error");
      consoleOutput.textContent = `Gagal menghubungi server Python: ${err.message}. Pastikan server.py sedang berjalan.`;
    }
  }

  function downloadBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function exportPngClientFallback(scale, filename) {
    const out = document.createElement("canvas");
    out.width = currentWidth * scale;
    out.height = currentHeight * scale;
    const octx = out.getContext("2d");
    octx.imageSmoothingEnabled = false;
    octx.drawImage(pixelCanvas, 0, 0, out.width, out.height);
    out.toBlob((blob) => {
      if (blob) downloadBlob(blob, filename);
    }, "image/png");
  }

  async function downloadPng() {
    if (!lastRgbaB64) {
      await runCode();
      if (!lastRgbaB64) return;
    }

    const scale = parseInt(exportScale.value, 10) || 1;
    let fname = (exportFilename.value || "").trim() || `pixel-art-${currentWidth}x${currentHeight}.png`;
    if (!fname.toLowerCase().endsWith(".png")) {
      fname += ".png";
    }

    try {
      const resp = await fetch("/api/export-png", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          width: currentWidth,
          height: currentHeight,
          rgba_b64: lastRgbaB64,
          scale,
          filename: fname
        })
      });

      if (!resp.ok) {
        const errData = await resp.json().catch(() => ({}));
        throw new Error(errData.error || "Gagal membuat PNG di server");
      }

      const blob = await resp.blob();
      downloadBlob(blob, fname);
    } catch (err) {
      // Fallback to browser canvas PNG export so user can always save PNG
      console.warn("Menggunakan fallback PNG browser:", err);
      exportPngClientFallback(scale, fname);
    }
  }

  function loadExample(key) {
    const ex = EXAMPLES[key] || EXAMPLES.heart;
    syncSizeUI(ex.w, ex.h);
    codeEditor.value = ex.code;
    updateLineNumbers();
    runCode();
  }

  // Event Listeners
  inputWidth.addEventListener("change", () => {
    syncSizeUI(inputWidth.value, inputHeight.value);
    runCode();
  });

  inputHeight.addEventListener("change", () => {
    syncSizeUI(inputWidth.value, inputHeight.value);
    runCode();
  });

  btnSwapSize.addEventListener("click", () => {
    syncSizeUI(inputHeight.value, inputWidth.value);
    runCode();
  });

  btnRandomSize.addEventListener("click", () => {
    const randW = Math.floor(Math.random() * (MAX_SIZE - MIN_SIZE + 1)) + MIN_SIZE;
    const randH = Math.floor(Math.random() * (MAX_SIZE - MIN_SIZE + 1)) + MIN_SIZE;
    syncSizeUI(randW, randH);
    runCode();
  });

  for (const chip of presetChips) {
    chip.addEventListener("click", () => {
      syncSizeUI(chip.dataset.w, chip.dataset.h);
      runCode();
    });
  }

  exampleSelect.addEventListener("change", () => {
    loadExample(exampleSelect.value);
  });

  btnClearCode.addEventListener("click", () => {
    exampleSelect.value = "blank";
    loadExample("blank");
  });

  btnRunTop.addEventListener("click", runCode);
  btnRunBox.addEventListener("click", runCode);
  btnDownloadPng.addEventListener("click", downloadPng);

  exportFilename.addEventListener("input", () => {
    filenameManuallyEdited = true;
  });

  colorPicker.addEventListener("input", updateColorButtons);
  alphaSlider.addEventListener("input", updateColorButtons);

  btnInsertHex.addEventListener("click", () => {
    const hex = colorPicker.value.toLowerCase();
    const alpha = parseInt(alphaSlider.value, 10);
    if (alpha < 255) {
      const aHex = alpha.toString(16).padStart(2, "0");
      insertAtCursor(`"${hex}${aHex}"`);
    } else {
      insertAtCursor(`"${hex}"`);
    }
  });

  btnInsertRgb.addEventListener("click", () => {
    const [r, g, b] = hexToRgb(colorPicker.value);
    const alpha = parseInt(alphaSlider.value, 10);
    if (alpha < 255) {
      insertAtCursor(`(${r}, ${g}, ${b}, ${alpha})`);
    } else {
      insertAtCursor(`(${r}, ${g}, ${b})`);
    }
  });

  codeEditor.addEventListener("input", updateLineNumbers);
  codeEditor.addEventListener("scroll", () => {
    lineNumbers.scrollTop = codeEditor.scrollTop;
  });

  codeEditor.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      runCode();
      return;
    }

    if (e.key === "Tab") {
      e.preventDefault();
      const start = codeEditor.selectionStart;
      const end = codeEditor.selectionEnd;
      const val = codeEditor.value;

      if (e.shiftKey) {
        const lineStart = val.lastIndexOf("\n", start - 1) + 1;
        if (val.slice(lineStart, lineStart + 4) === "    ") {
          codeEditor.value = val.slice(0, lineStart) + val.slice(lineStart + 4);
          codeEditor.setSelectionRange(Math.max(lineStart, start - 4), Math.max(lineStart, end - 4));
          updateLineNumbers();
        }
      } else {
        codeEditor.value = val.slice(0, start) + "    " + val.slice(end);
        codeEditor.setSelectionRange(start + 4, start + 4);
        updateLineNumbers();
      }
    }
  });

  zoomSelect.addEventListener("change", updateCanvasDisplay);

  btnGridToggle.addEventListener("click", () => {
    showGrid = !showGrid;
    btnGridToggle.classList.toggle("active", showGrid);
    updateCanvasDisplay();
  });

  bgSelect.addEventListener("change", () => {
    previewViewport.classList.remove("bg-checker", "bg-dark", "bg-light");
    if (bgSelect.value === "dark") previewViewport.classList.add("bg-dark");
    else if (bgSelect.value === "light") previewViewport.classList.add("bg-light");
    else previewViewport.classList.add("bg-checker");
  });

  pixelCanvas.addEventListener("mousemove", (e) => {
    const rect = pixelCanvas.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return;
    const x = Math.min(currentWidth - 1, Math.max(0, Math.floor(((e.clientX - rect.left) / rect.width) * currentWidth)));
    const y = Math.min(currentHeight - 1, Math.max(0, Math.floor(((e.clientY - rect.top) / rect.height) * currentHeight)));
    const idx = (y * currentWidth + x) * 4;
    const r = lastRgbaBytes[idx] || 0;
    const g = lastRgbaBytes[idx + 1] || 0;
    const b = lastRgbaBytes[idx + 2] || 0;
    const a = lastRgbaBytes[idx + 3] || 0;
    const hex = `#${r.toString(16).padStart(2, "0")}${g.toString(16).padStart(2, "0")}${b.toString(16).padStart(2, "0")}`;
    pixelInspector.innerHTML = `<span class="inspector-dot" style="background: rgba(${r},${g},${b},${(a / 255).toFixed(2)})"></span> X:${x}, Y:${y} | ${hex} | rgba(${r}, ${g}, ${b}, ${a})`;
  });

  pixelCanvas.addEventListener("mouseleave", () => {
    pixelInspector.textContent = "Arahkan kursor ke gambar untuk cek koordinat & warna piksel";
  });

  window.addEventListener("resize", updateCanvasDisplay);

  for (const tab of guideTabs) {
    tab.addEventListener("click", () => {
      for (const t of guideTabs) t.classList.remove("active");
      for (const p of tabPanes) p.classList.remove("active");
      tab.classList.add("active");
      document.getElementById(tab.dataset.tab)?.classList.add("active");
    });
  }

  // Init
  buildPaletteSwatches();
  updateColorButtons();
  loadExample("heart");
})();
