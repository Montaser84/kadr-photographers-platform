/* Kadr light editor — photo filters/colours + video trim/merge/text.
   Everything runs on the visitor's device (Canvas + MediaRecorder):
   nothing is processed on the free server, so hosting stays light.
   window.openKadrEditor("photo"|"video", onSave?) — onSave(blob, name, type)
   is optional; without it the result can only be downloaded. */
(() => {
  "use strict";
  const $ = (s, r) => (r || document).querySelector(s);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmtT = (s) => { s = Math.max(0, Math.round(s || 0)); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };

  const CSS = `
  .ke-back{position:fixed;inset:0;background:rgba(10,9,8,.72);z-index:4000;display:flex;align-items:flex-end;justify-content:center}
  .ke-box{background:var(--surface,#fff);color:var(--text,#181816);width:min(680px,100%);max-height:94vh;overflow:auto;border-radius:18px 18px 0 0;padding:16px}
  @media(min-width:640px){.ke-back{align-items:center}.ke-box{border-radius:18px}}
  .ke-head{display:flex;align-items:center;justify-content:space-between;gap:10px}
  .ke-head h2{margin:0;font-size:1.15rem}
  .ke-x{border:0;background:none;font-size:1.3rem;cursor:pointer;color:inherit}
  .ke-note{font-size:.84rem;color:var(--text-secondary,#5c5851);margin:6px 0 12px}
  .ke-canvas,.ke-video{width:100%;max-height:46vh;object-fit:contain;background:#111;border-radius:12px;display:block}
  .ke-row{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
  .ke-chip{border:1px solid var(--border-strong,rgba(0,0,0,.2));background:var(--surface-subtle,#f2eee8);color:inherit;border-radius:999px;padding:7px 14px;cursor:pointer;font-weight:700}
  .ke-chip.on{background:#b87c32;color:#fff;border-color:#b87c32}
  .ke-slider{display:grid;grid-template-columns:92px 1fr 44px;align-items:center;gap:8px;margin:6px 0;font-size:.9rem}
  .ke-slider input{width:100%}
  .ke-btn{border:0;border-radius:12px;padding:11px 18px;font-weight:800;cursor:pointer;background:#b87c32;color:#fff}
  .ke-btn.ghost{background:var(--surface-subtle,#f2eee8);color:inherit;border:1px solid var(--border-strong,rgba(0,0,0,.2))}
  .ke-btn:disabled{opacity:.5;cursor:wait}
  .ke-clip{border:1px solid var(--border,rgba(0,0,0,.1));border-radius:12px;padding:10px;margin:8px 0}
  .ke-clip b{display:block;margin-bottom:6px;word-break:break-all}
  .ke-in{width:100%;padding:10px;border-radius:10px;border:1px solid var(--border-strong,rgba(0,0,0,.2));background:var(--surface,#fff);color:inherit;margin:6px 0}
  .ke-prog{height:8px;border-radius:99px;background:var(--surface-subtle,#eee);overflow:hidden;margin:10px 0}
  .ke-prog i{display:block;height:100%;width:0;background:#b87c32;transition:width .3s}
  .ke-file{display:block;border:2px dashed var(--border-strong,rgba(0,0,0,.25));border-radius:14px;padding:22px;text-align:center;cursor:pointer;font-weight:800}`;
  function ensureCss() {
    if ($("#ke-css")) return;
    const st = document.createElement("style"); st.id = "ke-css"; st.textContent = CSS;
    document.head.appendChild(st);
  }

  function openEditor(mode, onSave) {
    ensureCss();
    document.querySelector(".ke-back")?.remove();
    const back = document.createElement("div");
    back.className = "ke-back";
    back.innerHTML = `<div class="ke-box" role="dialog" aria-modal="true">
      <div class="ke-head"><h2>${mode === "video" ? "🎬 مونتاج فيديو" : "🎨 تعديل صورة"}</h2>
      <button type="button" class="ke-x" aria-label="إغلاق">✕</button></div>
      <p class="ke-note">التعديل بيحصل على جهازك نفسه، مش على السيرفر — خفيف ومجاني.</p>
      <div class="ke-body"></div></div>`;
    document.body.appendChild(back);
    const close = () => { back.remove(); };
    $(".ke-x", back).onclick = close;
    back.addEventListener("click", (e) => { if (e.target === back) close(); });
    const body = $(".ke-body", back);
    if (mode === "video") videoEditor(body, onSave, close);
    else photoEditor(body, onSave, close);
  }

  function downloadBlob(blob, name) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }
  function resultButtons(body, getBlob, name, type, onSave, close) {
    const row = document.createElement("div"); row.className = "ke-row";
    const dl = document.createElement("button"); dl.className = "ke-btn ghost"; dl.textContent = "⬇ تنزيل النتيجة";
    dl.onclick = async () => { const b = await getBlob(); if (b) downloadBlob(b, name); };
    row.appendChild(dl);
    if (onSave) {
      const sv = document.createElement("button"); sv.className = "ke-btn"; sv.textContent = "رفع للمعرض";
      sv.onclick = async () => {
        const b = await getBlob(); if (!b) return;
        if (b.size > 50 * 1024 * 1024) { alert("النتيجة أكبر من 50 ميجابايت، قصّر الفيديو شوية."); return; }
        sv.disabled = true; sv.textContent = "جاري الرفع…";
        try { await onSave(b, name, type); close(); }
        catch (e) { alert(e?.message || "حصل خطأ في الرفع"); sv.disabled = false; sv.textContent = "رفع للمعرض"; }
      };
      row.appendChild(sv);
    }
    body.appendChild(row);
    return row;
  }

  /* ---------------- Photo: filters + colours ---------------- */
  const PRESETS = [
    ["طبيعي", {}],
    ["أبيض وأسود", { gray: 100 }],
    ["سيبيا", { sepia: 70, sat: 80 }],
    ["حيوي", { sat: 160, con: 115 }],
    ["دافي", { sepia: 35, sat: 120, bri: 105 }],
    ["بارد", { hue: -15, sat: 110, bri: 102 }],
    ["سينمائي", { con: 125, sat: 75, bri: 96 }],
    ["ناعم", { bri: 112, con: 88, sat: 90 }],
  ];
  function photoEditor(body, onSave, close) {
    body.innerHTML = `<label class="ke-file">📷 اختر صورة للتعديل<input type="file" accept="image/*" hidden></label><div class="ke-stage"></div>`;
    const input = $("input", body), stage = $(".ke-stage", body);
    input.onchange = () => {
      const file = input.files?.[0]; if (!file) return;
      const img = new Image();
      img.onload = () => {
        URL.revokeObjectURL(img.src);
        const vals = { bri: 100, con: 100, sat: 100, hue: 0, sepia: 0, gray: 0 };
        stage.innerHTML = `<canvas class="ke-canvas"></canvas>
          <div class="ke-row">${PRESETS.map((p, i) => `<button type="button" class="ke-chip${i === 0 ? " on" : ""}" data-p="${i}">${p[0]}</button>`).join("")}</div>
          ${[["bri", "السطوع", 40, 180], ["con", "التباين", 40, 180], ["sat", "تشبع الألوان", 0, 220], ["hue", "درجة اللون", -90, 90], ["sepia", "سيبيا", 0, 100], ["gray", "أبيض وأسود", 0, 100]]
            .map(([k, label, mn, mx]) => `<label class="ke-slider"><span>${label}</span><input type="range" min="${mn}" max="${mx}" value="${vals[k]}" data-k="${k}"><output data-o="${k}">${vals[k]}</output></label>`).join("")}`;
        const canvas = $("canvas", stage);
        const scale = Math.min(1, 1920 / Math.max(img.naturalWidth, img.naturalHeight));
        canvas.width = Math.round(img.naturalWidth * scale);
        canvas.height = Math.round(img.naturalHeight * scale);
        const ctx = canvas.getContext("2d");
        const draw = () => {
          ctx.filter = `brightness(${vals.bri}%) contrast(${vals.con}%) saturate(${vals.sat}%) hue-rotate(${vals.hue}deg) sepia(${vals.sepia}%) grayscale(${vals.gray}%)`;
          ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
          stage.querySelectorAll("[data-o]").forEach((o) => { o.textContent = vals[o.dataset.o]; });
          stage.querySelectorAll("[data-k]").forEach((r) => { r.value = vals[r.dataset.k]; });
        };
        stage.querySelectorAll("[data-k]").forEach((r) => r.addEventListener("input", () => { vals[r.dataset.k] = Number(r.value); draw(); }));
        stage.querySelectorAll("[data-p]").forEach((b) => b.addEventListener("click", () => {
          Object.assign(vals, { bri: 100, con: 100, sat: 100, hue: 0, sepia: 0, gray: 0 }, PRESETS[Number(b.dataset.p)][1]);
          stage.querySelectorAll("[data-p]").forEach((x) => x.classList.toggle("on", x === b));
          draw();
        }));
        draw();
        resultButtons(stage, () => new Promise((res) => canvas.toBlob(res, "image/jpeg", 0.92)),
          "kadr-photo.jpg", "photo", onSave, close);
      };
      img.src = URL.createObjectURL(file);
    };
  }

  /* ---------------- Video: trim + merge + text ---------------- */
  function videoEditor(body, onSave, close) {
    body.innerHTML = `
      <label class="ke-file">🎞 اختر فيديو أو أكتر (للدمج اختر كذا واحد)<input type="file" accept="video/*" multiple hidden></label>
      <div class="ke-clips"></div>
      <div class="ke-tools" hidden>
        <input class="ke-in ke-text" maxlength="80" placeholder="اكتب نص يظهر على الفيديو (اختياري)">
        <div class="ke-row">
          <label>مكان النص <select class="ke-in ke-pos" style="width:auto;display:inline-block">
            <option value="bottom">تحت</option><option value="center">في النص</option><option value="top">فوق</option></select></label>
          <label>لون النص <input type="color" class="ke-color" value="#ffffff"></label>
        </div>
        <video class="ke-video" controls playsinline muted></video>
        <div class="ke-prog" hidden><i></i></div>
        <p class="ke-note ke-status"></p>
        <div class="ke-row"><button type="button" class="ke-btn ke-export">🎬 اعمل الفيديو</button></div>
        <div class="ke-result"></div>
      </div>`;
    const input = $("input[type=file]", body), clipsBox = $(".ke-clips", body), tools = $(".ke-tools", body);
    const preview = $(".ke-video", body), status = $(".ke-status", body);
    let clips = [], resultBlob = null;

    input.onchange = async () => {
      clips = [];
      for (const file of input.files || []) {
        const url = URL.createObjectURL(file);
        const dur = await new Promise((res) => {
          const v = document.createElement("video");
          v.preload = "metadata"; v.src = url;
          v.onloadedmetadata = () => res(v.duration || 0);
          v.onerror = () => res(0);
        });
        clips.push({ file, url, dur, start: 0, end: dur });
      }
      if (!clips.length) return;
      tools.hidden = false;
      preview.src = clips[0].url;
      clipsBox.innerHTML = clips.map((c, i) => `<div class="ke-clip"><b>${i + 1}. ${esc(c.file.name)} · ${fmtT(c.dur)}</b>
        <label class="ke-slider"><span>القص من</span><input type="range" min="0" max="${c.dur}" step="0.1" value="0" data-i="${i}" data-f="start"><output>${fmtT(0)}</output></label>
        <label class="ke-slider"><span>لحد</span><input type="range" min="0" max="${c.dur}" step="0.1" value="${c.dur}" data-i="${i}" data-f="end"><output>${fmtT(c.dur)}</output></label></div>`).join("");
      clipsBox.querySelectorAll("input[type=range]").forEach((r) => r.addEventListener("input", () => {
        const c = clips[Number(r.dataset.i)];
        c[r.dataset.f] = Number(r.value);
        if (c.end - c.start < 0.5) { if (r.dataset.f === "start") c.start = c.end - 0.5; else c.end = c.start + 0.5; r.value = c[r.dataset.f]; }
        r.nextElementSibling.textContent = fmtT(c[r.dataset.f]);
        preview.src = c.url; preview.currentTime = c.start;
      }));
      status.textContent = clips.length > 1
        ? `هيتدمج ${clips.length} فيديو ورا بعض بالترتيب ده.`
        : "حرّك «القص من / لحد» عشان تقص الفيديو.";
    };

    $(".ke-export", body).onclick = async () => {
      if (!clips.length) return;
      if (!window.MediaRecorder) { alert("المتصفح ده مش بيدعم عمل الفيديو، جرّب كروم."); return; }
      const btn = $(".ke-export", body), prog = $(".ke-prog", body), bar = $("i", prog);
      btn.disabled = true; prog.hidden = false; bar.style.width = "0%";
      $(".ke-result", body).innerHTML = "";
      const total = clips.reduce((s, c) => s + (c.end - c.start), 0);
      status.textContent = `بيتعمل الفيديو (${fmtT(total)})… سيب الصفحة مفتوحة لحد ما يخلص.`;
      try {
        resultBlob = await renderVideo(clips, {
          text: $(".ke-text", body).value.trim(),
          pos: $(".ke-pos", body).value,
          color: $(".ke-color", body).value,
        }, (done) => { bar.style.width = Math.min(100, (done / total) * 100) + "%"; });
        const url = URL.createObjectURL(resultBlob);
        $(".ke-result", body).innerHTML = `<video class="ke-video" controls playsinline src="${url}"></video>`;
        resultButtons($(".ke-result", body), async () => resultBlob, "kadr-video.webm", "video", onSave, close);
        status.textContent = "خلص! شوف النتيجة ونزّلها أو ارفعها للمعرض.";
      } catch (e) {
        status.textContent = "حصل خطأ: " + (e?.message || e);
      } finally { btn.disabled = false; }
    };
  }

  async function renderVideo(clips, opts, onProgress) {
    const first = document.createElement("video");
    first.src = clips[0].url; first.muted = true;
    await new Promise((res, rej) => { first.onloadedmetadata = res; first.onerror = rej; });
    const scale = Math.min(1, 1280 / Math.max(first.videoWidth || 1280, first.videoHeight || 720));
    const W = Math.max(2, Math.round((first.videoWidth || 1280) * scale / 2) * 2);
    const H = Math.max(2, Math.round((first.videoHeight || 720) * scale / 2) * 2);
    const canvas = document.createElement("canvas"); canvas.width = W; canvas.height = H;
    const ctx = canvas.getContext("2d");
    const stream = canvas.captureStream(30);
    // Carry the clips' sound into the recording when the browser allows it.
    let audioCtx = null, audioDest = null;
    try {
      audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      audioDest = audioCtx.createMediaStreamDestination();
      audioDest.stream.getAudioTracks().forEach((t) => stream.addTrack(t));
    } catch { audioCtx = null; }
    const mime = ["video/webm;codecs=vp9,opus", "video/webm;codecs=vp8,opus", "video/webm"]
      .find((m) => MediaRecorder.isTypeSupported(m)) || "";
    const rec = new MediaRecorder(stream, mime ? { mimeType: mime, videoBitsPerSecond: 5_000_000 } : undefined);
    const chunks = [];
    rec.ondataavailable = (e) => { if (e.data.size) chunks.push(e.data); };
    const stopped = new Promise((res) => { rec.onstop = res; });
    rec.start(250);
    let doneBefore = 0;
    for (const clip of clips) {
      const v = document.createElement("video");
      v.src = clip.url; v.playsInline = true; v.crossOrigin = "anonymous";
      if (audioCtx) {
        try { audioCtx.createMediaElementSource(v).connect(audioDest); } catch { v.muted = true; }
      } else v.muted = true;
      await new Promise((res, rej) => { v.onloadedmetadata = res; v.onerror = rej; });
      v.currentTime = clip.start;
      await new Promise((res) => { v.onseeked = res; setTimeout(res, 800); });
      await v.play();
      await new Promise((resolve) => {
        const tick = () => {
          // Cover-fit the clip into the canvas.
          const s = Math.max(W / v.videoWidth, H / v.videoHeight);
          const w = v.videoWidth * s, h = v.videoHeight * s;
          ctx.fillStyle = "#000"; ctx.fillRect(0, 0, W, H);
          ctx.drawImage(v, (W - w) / 2, (H - h) / 2, w, h);
          if (opts.text) {
            const fs = Math.round(H * 0.055);
            ctx.font = `800 ${fs}px Tajawal, Arial, sans-serif`;
            ctx.textAlign = "center"; ctx.textBaseline = "middle";
            const y = opts.pos === "top" ? H * 0.1 : opts.pos === "center" ? H * 0.5 : H * 0.9;
            ctx.lineWidth = Math.max(3, fs / 8); ctx.strokeStyle = "rgba(0,0,0,.75)";
            ctx.strokeText(opts.text, W / 2, y, W * 0.92);
            ctx.fillStyle = opts.color; ctx.fillText(opts.text, W / 2, y, W * 0.92);
          }
          onProgress(doneBefore + Math.max(0, Math.min(v.currentTime, clip.end) - clip.start));
          if (v.currentTime >= clip.end || v.ended) { v.pause(); resolve(); return; }
          requestAnimationFrame(tick);
        };
        tick();
      });
      doneBefore += clip.end - clip.start;
    }
    rec.stop(); await stopped;
    if (audioCtx) audioCtx.close().catch(() => {});
    return new Blob(chunks, { type: "video/webm" });
  }

  window.openKadrEditor = openEditor;
  // Deep link (the app's montage button): /?editor=video or /?editor=photo
  document.addEventListener("DOMContentLoaded", () => {
    const mode = new URLSearchParams(location.search).get("editor");
    if (mode === "video" || mode === "photo") setTimeout(() => openEditor(mode), 400);
  });
})();
