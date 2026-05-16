"""index.html を確実に UTF-8 で書き出すビルドスクリプト。"""
from pathlib import Path

HTML = r"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>絵文字スライサー｜LINE Creators 265 chars</title>
<script src="https://cdn.jsdelivr.net/npm/jszip@3.10.1/dist/jszip.min.js"></script>
<style>
  :root {
    --bg: #0f1419;
    --panel: #1a2129;
    --panel-2: #232c36;
    --border: #2d3744;
    --text: #e6edf3;
    --muted: #8b949e;
    --accent: #58a6ff;
    --accent-2: #3fb950;
    --danger: #f85149;
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Hiragino Sans", "Noto Sans JP", sans-serif;
    line-height: 1.5;
    padding: 24px;
    max-width: 1200px;
    margin: 0 auto;
  }
  h1 { margin: 0 0 4px; font-size: 24px; letter-spacing: 0.02em; }
  .sub { color: var(--muted); font-size: 13px; margin-bottom: 24px; }
  .panel { background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 18px; margin-bottom: 18px; }
  .panel h2 { font-size: 14px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); margin: 0 0 12px; font-weight: 600; }
  .drop-zone { border: 2px dashed var(--border); border-radius: 10px; padding: 36px 16px; text-align: center; cursor: pointer; transition: border-color 0.2s, background 0.2s; }
  .drop-zone.dragover { border-color: var(--accent); background: rgba(88, 166, 255, 0.08); }
  .drop-zone .big { font-size: 16px; margin-bottom: 6px; }
  .drop-zone .small { color: var(--muted); font-size: 13px; }
  input[type=file] { display: none; }
  .slots { display: grid; grid-template-columns: repeat(7, 1fr); gap: 10px; }
  @media (max-width: 900px) { .slots { grid-template-columns: repeat(4, 1fr); } }
  .slot { background: var(--panel-2); border: 2px dashed var(--border); border-radius: 8px; aspect-ratio: 3 / 2; display: flex; flex-direction: column; align-items: center; justify-content: center; position: relative; overflow: hidden; transition: border-color 0.15s, background 0.15s; }
  .slot.dragover { border-color: var(--accent); background: rgba(88, 166, 255, 0.12); }
  .slot.filled { border-style: solid; border-color: var(--border); cursor: grab; }
  .slot.filled:active { cursor: grabbing; }
  .slot .label { position: absolute; top: 6px; left: 8px; font-size: 11px; font-weight: 600; background: rgba(0, 0, 0, 0.55); color: #fff; padding: 2px 6px; border-radius: 4px; z-index: 2; pointer-events: none; }
  .slot .expect { position: absolute; bottom: 6px; left: 8px; font-size: 11px; color: var(--muted); background: rgba(0, 0, 0, 0.55); padding: 2px 6px; border-radius: 4px; z-index: 2; pointer-events: none; }
  .slot img { width: 100%; height: 100%; object-fit: contain; background: #000; pointer-events: none; }
  .slot .placeholder { color: var(--muted); font-size: 12px; text-align: center; padding: 4px; }
  .slot .remove { position: absolute; top: 4px; right: 4px; background: rgba(0, 0, 0, 0.6); color: #fff; border: none; border-radius: 4px; width: 22px; height: 22px; cursor: pointer; font-size: 14px; line-height: 1; z-index: 3; }
  .slot .remove:hover { background: var(--danger); }
  .settings { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; }
  .field { display: flex; flex-direction: column; gap: 4px; }
  .field label { font-size: 12px; color: var(--muted); }
  .field input[type=number] { background: var(--bg); color: var(--text); border: 1px solid var(--border); border-radius: 6px; padding: 6px 8px; font-size: 14px; font-family: inherit; }
  .field input[type=number]:focus { outline: none; border-color: var(--accent); }
  .checkbox-row { display: flex; align-items: center; gap: 8px; margin-top: 8px; font-size: 13px; }
  .checkbox-row input { accent-color: var(--accent); }
  .actions { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
  button.primary, button.secondary { background: var(--accent); color: #0a0e12; border: none; border-radius: 8px; padding: 12px 22px; font-size: 14px; font-weight: 600; cursor: pointer; transition: filter 0.15s, opacity 0.15s; font-family: inherit; }
  button.secondary { background: var(--panel-2); color: var(--text); border: 1px solid var(--border); }
  button.primary:hover:not(:disabled), button.secondary:hover:not(:disabled) { filter: brightness(1.1); }
  button.primary:disabled, button.secondary:disabled { opacity: 0.4; cursor: not-allowed; }
  .progress { flex: 1; height: 8px; background: var(--panel-2); border-radius: 4px; overflow: hidden; min-width: 200px; }
  .progress .bar { height: 100%; background: var(--accent-2); width: 0%; transition: width 0.2s; }
  .status { color: var(--muted); font-size: 13px; min-height: 1.5em; }
  .status.error { color: var(--danger); }
  .status.success { color: var(--accent-2); }
  .help { color: var(--muted); font-size: 12px; margin-top: 8px; line-height: 1.6; }
  .help code { background: var(--panel-2); padding: 1px 5px; border-radius: 3px; font-size: 11px; }
  details summary { cursor: pointer; color: var(--muted); font-size: 13px; user-select: none; }
  details[open] summary { margin-bottom: 8px; }
  .preview-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(64px, 1fr)); gap: 4px; margin-top: 12px; max-height: 320px; overflow-y: auto; padding: 4px; background: var(--bg); border-radius: 6px; }
  .preview-grid .cell { aspect-ratio: 1; background: #000; border-radius: 3px; overflow: hidden; position: relative; }
  .preview-grid .cell img { width: 100%; height: 100%; object-fit: contain; }
  .preview-grid .cell .n { position: absolute; bottom: 0; right: 0; font-size: 9px; background: rgba(0, 0, 0, 0.7); padding: 0 3px; color: #fff; border-radius: 2px 0 0 0; }
</style>
</head>
<body>

<h1>絵文字スライサー</h1>
<div class="sub">LINE Creators 絵文字フォーマット (8×5グリッド × 7枚 = 265文字) を 180×180px に切り出して ZIP 出力</div>

<div class="panel">
  <h2>① ファイルをアップロード</h2>
  <div id="drop" class="drop-zone">
    <div class="big">PNG ファイルをドラッグ＆ドロップ または クリックで選択</div>
    <div class="small">複数選択可 (最大7枚)。1536×1024px 推奨。</div>
    <input id="file-input" type="file" accept="image/png,image/jpeg,image/webp" multiple />
  </div>
</div>

<div class="panel">
  <h2>② 7スロットに割り当て (ドラッグで並び替え)</h2>
  <div id="slots" class="slots"></div>
  <div class="help">
    各スロットの左下が「期待される先頭文字」です。読み込んだ画像はファイル名順(<code>01.png</code>〜)で自動配置されます。違っていればスロット間でドラッグして入れ替えてください。
  </div>
</div>

<div class="panel">
  <h2>③ 切り出し設定</h2>
  <div class="settings">
    <div class="field"><label>開始X (px)</label><input id="opt-x" type="number" value="48" min="0" /></div>
    <div class="field"><label>開始Y (px)</label><input id="opt-y" type="number" value="62" min="0" /></div>
    <div class="field"><label>セルサイズ (px)</label><input id="opt-size" type="number" value="180" min="1" /></div>
    <div class="field"><label>列数</label><input id="opt-cols" type="number" value="8" min="1" /></div>
    <div class="field"><label>行数</label><input id="opt-rows" type="number" value="5" min="1" /></div>
    <div class="field"><label>内側パディング (px)</label><input id="opt-pad" type="number" value="0" min="0" /></div>
    <div class="field"><label>出力サイズ (px)</label><input id="opt-out" type="number" value="180" min="1" /></div>
  </div>
  <div class="checkbox-row">
    <input id="opt-skip" type="checkbox" checked />
    <label for="opt-skip">空セル(背景緑のみ)を自動スキップする</label>
  </div>
  <div class="checkbox-row">
    <input id="opt-preview" type="checkbox" checked />
    <label for="opt-preview">処理後にサムネイル一覧をプレビュー表示</label>
  </div>
  <details style="margin-top: 12px;">
    <summary>空セル判定のしきい値 (上級設定)</summary>
    <div class="settings" style="margin-top: 8px;">
      <div class="field"><label>緑成分の最小値</label><input id="opt-greenmin" type="number" value="180" min="0" max="255" /></div>
      <div class="field"><label>赤+青の最大合計</label><input id="opt-rbmax" type="number" value="220" min="0" max="510" /></div>
      <div class="field"><label>非緑ピクセル比 (%)</label><input id="opt-nonbg" type="number" value="3" min="0" max="100" step="0.5" /></div>
    </div>
    <div class="help">セル中の「緑背景でないピクセル」が指定%未満なら空とみなしてスキップします。</div>
  </details>
</div>

<div class="panel">
  <h2>④ 実行</h2>
  <div class="actions">
    <button id="run" class="primary" disabled>処理開始 ＆ ZIP ダウンロード</button>
    <button id="clear" class="secondary">リセット</button>
    <div class="progress"><div id="bar" class="bar"></div></div>
  </div>
  <div id="status" class="status"></div>
</div>

<div id="preview-panel" class="panel" style="display: none;">
  <h2>プレビュー</h2>
  <div id="preview" class="preview-grid"></div>
</div>

<script>
"use strict";

const SLOT_COUNT = 7;
const SLOT_LABELS = [
  { id: 1, hint: "あ い う …" },
  { id: 2, hint: "る れ ろ …" },
  { id: 3, hint: "ア イ ウ …" },
  { id: 4, hint: "ル レ ロ …" },
  { id: 5, hint: "ー A B …" },
  { id: 6, hint: "n o p …" },
  { id: 7, hint: "] | ; …" },
];

const PER_FILE_COUNT = 40;
const FILE7_CHAR_COUNT = 25;

const $ = (s) => document.querySelector(s);
const dropZone = $("#drop");
const fileInput = $("#file-input");
const slotsEl = $("#slots");
const runBtn = $("#run");
const clearBtn = $("#clear");
const statusEl = $("#status");
const barEl = $("#bar");
const previewPanel = $("#preview-panel");
const previewEl = $("#preview");

const state = { slots: Array(SLOT_COUNT).fill(null) };

function buildSlots() {
  slotsEl.innerHTML = "";
  SLOT_LABELS.forEach((s, i) => {
    const div = document.createElement("div");
    div.className = "slot";
    div.dataset.index = String(i);
    div.innerHTML = `
      <div class="label">${String(s.id).padStart(2, "0")}.png</div>
      <div class="expect">${s.hint}</div>
      <div class="placeholder">未割り当て</div>
    `;
    div.addEventListener("dragover", onSlotDragOver);
    div.addEventListener("dragleave", onSlotDragLeave);
    div.addEventListener("drop", onSlotDrop);
    div.addEventListener("dragstart", onSlotDragStart);
    slotsEl.appendChild(div);
  });
}

function renderSlots() {
  Array.from(slotsEl.children).forEach((slot, i) => {
    const item = state.slots[i];
    const label = SLOT_LABELS[i];
    slot.innerHTML = `
      <div class="label">${String(label.id).padStart(2, "0")}.png</div>
      <div class="expect">${label.hint}</div>
    `;
    if (item) {
      slot.classList.add("filled");
      slot.draggable = true;
      const img = document.createElement("img");
      img.src = item.url;
      img.alt = item.name;
      slot.appendChild(img);
      const rm = document.createElement("button");
      rm.className = "remove";
      rm.innerHTML = "×";
      rm.title = "外す";
      rm.addEventListener("click", (e) => {
        e.stopPropagation();
        state.slots[i] = null;
        renderSlots();
        updateRunState();
      });
      slot.appendChild(rm);
    } else {
      slot.classList.remove("filled");
      slot.draggable = false;
      const p = document.createElement("div");
      p.className = "placeholder";
      p.textContent = "未割り当て";
      slot.appendChild(p);
    }
  });
}

let dragFromIndex = null;
function onSlotDragStart(e) {
  const idx = Number(e.currentTarget.dataset.index);
  if (!state.slots[idx]) { e.preventDefault(); return; }
  dragFromIndex = idx;
  e.dataTransfer.effectAllowed = "move";
  try { e.dataTransfer.setData("text/plain", String(idx)); } catch (_) {}
}
function onSlotDragOver(e) {
  if (dragFromIndex === null) return;
  e.preventDefault();
  e.currentTarget.classList.add("dragover");
}
function onSlotDragLeave(e) { e.currentTarget.classList.remove("dragover"); }
function onSlotDrop(e) {
  e.preventDefault();
  e.currentTarget.classList.remove("dragover");
  if (dragFromIndex === null) return;
  const to = Number(e.currentTarget.dataset.index);
  if (to === dragFromIndex) { dragFromIndex = null; return; }
  const a = state.slots[dragFromIndex];
  const b = state.slots[to];
  state.slots[to] = a;
  state.slots[dragFromIndex] = b;
  dragFromIndex = null;
  renderSlots();
}

dropZone.addEventListener("click", () => fileInput.click());
dropZone.addEventListener("dragover", (e) => { e.preventDefault(); dropZone.classList.add("dragover"); });
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragover"));
dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("dragover");
  handleFiles(e.dataTransfer.files);
});
fileInput.addEventListener("change", () => handleFiles(fileInput.files));

async function handleFiles(fileList) {
  const files = Array.from(fileList).filter((f) => f.type.startsWith("image/"));
  if (!files.length) return;
  files.sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }));
  for (const f of files) {
    const url = URL.createObjectURL(f);
    const item = { name: f.name, file: f, url };
    const stem = f.name.replace(/\.[^.]+$/, "");
    const m = stem.match(/(\d+)/);
    let placed = false;
    if (m) {
      const n = parseInt(m[1], 10);
      if (n >= 1 && n <= SLOT_COUNT && !state.slots[n - 1]) {
        state.slots[n - 1] = item;
        placed = true;
      }
    }
    if (!placed) {
      const empty = state.slots.findIndex((s) => s === null);
      if (empty >= 0) state.slots[empty] = item;
      else { URL.revokeObjectURL(url); }
    }
  }
  renderSlots();
  updateRunState();
  setStatus(`${state.slots.filter(Boolean).length}/${SLOT_COUNT} 枚割り当て済み`);
}

function updateRunState() { runBtn.disabled = state.slots.filter(Boolean).length === 0; }
function setStatus(msg, kind = "") {
  statusEl.className = "status" + (kind ? " " + kind : "");
  statusEl.textContent = msg;
}
function setProgress(p) { barEl.style.width = Math.round(p * 100) + "%"; }

clearBtn.addEventListener("click", () => {
  state.slots.forEach((s) => s && URL.revokeObjectURL(s.url));
  state.slots = Array(SLOT_COUNT).fill(null);
  renderSlots();
  updateRunState();
  setStatus("");
  setProgress(0);
  previewPanel.style.display = "none";
  previewEl.innerHTML = "";
});

function loadImage(src) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = reject;
    img.src = src;
  });
}

function isCellEmpty(ctx, x, y, w, h, opts) {
  const data = ctx.getImageData(x, y, w, h).data;
  const { greenMin, rbMax, nonBgPct } = opts;
  let nonBg = 0;
  const total = data.length / 4;
  for (let i = 0; i < data.length; i += 4) {
    const r = data[i], g = data[i + 1], b = data[i + 2];
    if (!(g >= greenMin && (r + b) <= rbMax)) nonBg++;
  }
  return (nonBg / total) * 100 < nonBgPct;
}

async function processAll() {
  const opt = {
    x: parseInt($("#opt-x").value, 10),
    y: parseInt($("#opt-y").value, 10),
    size: parseInt($("#opt-size").value, 10),
    cols: parseInt($("#opt-cols").value, 10),
    rows: parseInt($("#opt-rows").value, 10),
    pad: parseInt($("#opt-pad").value, 10),
    out: parseInt($("#opt-out").value, 10),
    skip: $("#opt-skip").checked,
    showPreview: $("#opt-preview").checked,
    greenMin: parseInt($("#opt-greenmin").value, 10),
    rbMax: parseInt($("#opt-rbmax").value, 10),
    nonBgPct: parseFloat($("#opt-nonbg").value),
  };

  runBtn.disabled = true;
  clearBtn.disabled = true;
  setStatus("処理開始…");
  setProgress(0);
  previewPanel.style.display = "none";
  previewEl.innerHTML = "";

  const zip = new JSZip();
  const folderName = "numbered_chars";
  const folder = zip.folder(folderName);

  const slots = state.slots.map((s, i) => ({ slot: i + 1, item: s })).filter((x) => x.item);

  let savedTotal = 0;
  let skippedTotal = 0;
  const totalCellsEstimate = slots.reduce((a, s) => a + (s.slot === 7 ? FILE7_CHAR_COUNT : PER_FILE_COUNT), 0);
  let processedCells = 0;
  const previewItems = [];

  try {
    for (const { slot, item } of slots) {
      setStatus(`処理中: ${String(slot).padStart(2, "0")}.png (${item.name})`);
      const img = await loadImage(item.url);

      const srcCanvas = document.createElement("canvas");
      srcCanvas.width = img.naturalWidth;
      srcCanvas.height = img.naturalHeight;
      const srcCtx = srcCanvas.getContext("2d", { willReadFrequently: true });
      srcCtx.drawImage(img, 0, 0);

      const cellLimit = slot === 7 ? FILE7_CHAR_COUNT : PER_FILE_COUNT;
      const baseNumber = (slot - 1) * PER_FILE_COUNT + 1;

      for (let i = 0; i < cellLimit; i++) {
        const row = Math.floor(i / opt.cols);
        const col = i % opt.cols;
        const sx = opt.x + col * opt.size + opt.pad;
        const sy = opt.y + row * opt.size + opt.pad;
        const sw = opt.size - opt.pad * 2;
        const sh = opt.size - opt.pad * 2;

        if (sx + sw > srcCanvas.width || sy + sh > srcCanvas.height) {
          processedCells++;
          continue;
        }
        if (opt.skip && isCellEmpty(srcCtx, sx, sy, sw, sh, opt)) {
          skippedTotal++;
          processedCells++;
          setProgress(processedCells / totalCellsEstimate);
          continue;
        }

        const outCanvas = document.createElement("canvas");
        outCanvas.width = opt.out;
        outCanvas.height = opt.out;
        const outCtx = outCanvas.getContext("2d");
        outCtx.imageSmoothingEnabled = true;
        outCtx.imageSmoothingQuality = "high";
        outCtx.drawImage(srcCanvas, sx, sy, sw, sh, 0, 0, opt.out, opt.out);

        const number = baseNumber + i;
        const name = String(number).padStart(3, "0") + ".png";
        const blob = await new Promise((res) => outCanvas.toBlob(res, "image/png"));
        folder.file(name, blob);
        savedTotal++;

        if (opt.showPreview) previewItems.push({ number, url: URL.createObjectURL(blob) });

        processedCells++;
        setProgress(processedCells / totalCellsEstimate);
        if (processedCells % 20 === 0) await new Promise((r) => setTimeout(r, 0));
      }
    }

    setStatus(`ZIP 生成中… (${savedTotal} ファイル)`);
    const blob = await zip.generateAsync(
      { type: "blob", compression: "DEFLATE", compressionOptions: { level: 6 } },
      (meta) => setProgress(meta.percent / 100)
    );
    const a = document.createElement("a");
    const url = URL.createObjectURL(blob);
    a.href = url;
    a.download = `${folderName}.zip`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);

    setStatus(`完了 ✓  保存: ${savedTotal} / スキップ: ${skippedTotal}`, "success");
    setProgress(1);

    if (opt.showPreview && previewItems.length) {
      previewItems.sort((a, b) => a.number - b.number);
      previewItems.forEach(({ number, url }) => {
        const cell = document.createElement("div");
        cell.className = "cell";
        const im = document.createElement("img");
        im.src = url;
        const n = document.createElement("span");
        n.className = "n";
        n.textContent = String(number).padStart(3, "0");
        cell.appendChild(im);
        cell.appendChild(n);
        previewEl.appendChild(cell);
      });
      previewPanel.style.display = "";
    }
  } catch (err) {
    console.error(err);
    setStatus(`エラー: ${err && err.message ? err.message : String(err)}`, "error");
  } finally {
    runBtn.disabled = false;
    clearBtn.disabled = false;
  }
}

runBtn.addEventListener("click", processAll);

buildSlots();
renderSlots();
</script>
</body>
</html>
"""

out = Path(__file__).parent / "index.html"
out.write_text(HTML, encoding="utf-8")
size = out.stat().st_size
ja_count = sum(1 for c in HTML if ord(c) > 127)
print(f"Wrote {out}")
print(f"  size: {size} bytes")
print(f"  non-ascii chars in source: {ja_count}")
