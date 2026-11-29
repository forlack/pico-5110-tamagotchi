// Name: Pico Nokia 5110
// ID: piconokia5110
// Description: Block-code the Raspberry Pi Pico (RP2040) + Nokia 5110 84x48 LCD, Piezo (GP11), Button (GP14), and Potentiometer (GP27).
// License: MIT

(function (Scratch) {
  'use strict';

  if (!Scratch.extensions.unsandboxed) {
    throw new Error('Pico Nokia 5110 extension must be loaded unsandboxed.');
  }

  const LCD_WIDTH = 84;
  const LCD_HEIGHT = 48;

  // Classic Nokia 5110 greenish-gray monochrome LCD palette
  const LCD_BG_COLOR = '#9cb86c';
  const LCD_FG_COLOR = '#1b2612';

  // Starter sprite presets encoded as "<W>x<H>:<HEX>" (row-major MSB-first bits)
  const PRESET_SMILEY = '8x8:3C42A581A599423C';
  const PRESET_HEART  = '8x7:66FFFFFF7E3C18';
  const PRESET_BLANK  = '8x8:0000000000000000';

  function encodeSpriteBits(w, h, bits) {
    const total = w * h;
    let hex = '';
    for (let i = 0; i < total; i += 4) {
      let nibble = 0;
      for (let b = 0; b < 4; b++) {
        nibble <<= 1;
        if (i + b < total && bits[i + b]) nibble |= 1;
      }
      hex += nibble.toString(16).toUpperCase();
    }
    return `${w}x${h}:${hex}`;
  }

  function decodeSpriteBits(str, fallbackW, fallbackH) {
    const s = String(str || '').trim();
    const match = s.match(/^(\d+)x(\d+):([0-9a-fA-F]*)$/);
    let srcW = fallbackW;
    let srcH = fallbackH;
    let hex = '';
    if (match) {
      srcW = Math.max(1, Math.min(LCD_WIDTH, parseInt(match[1], 10)));
      srcH = Math.max(1, Math.min(LCD_HEIGHT, parseInt(match[2], 10)));
      hex = match[3];
    }
    const srcBits = new Uint8Array(srcW * srcH);
    let bitIdx = 0;
    for (let i = 0; i < hex.length && bitIdx < srcBits.length; i++) {
      const nibble = parseInt(hex[i], 16);
      if (Number.isNaN(nibble)) continue;
      for (let b = 3; b >= 0 && bitIdx < srcBits.length; b--) {
        srcBits[bitIdx++] = (nibble >> b) & 1;
      }
    }

    // Copy into target fallbackW x fallbackH grid (preserving overlapping pixels)
    const outW = Math.max(1, Math.min(LCD_WIDTH, Math.round(fallbackW) || srcW));
    const outH = Math.max(1, Math.min(LCD_HEIGHT, Math.round(fallbackH) || srcH));
    const outBits = new Uint8Array(outW * outH);
    const copyW = Math.min(srcW, outW);
    const copyH = Math.min(srcH, outH);
    for (let y = 0; y < copyH; y++) {
      for (let x = 0; x < copyW; x++) {
        outBits[y * outW + x] = srcBits[y * srcW + x];
      }
    }
    return { w: outW, h: outH, bits: outBits };
  }

  // Standard 5x7 pixel font (ASCII 32..95, lowercase auto-mapped to uppercase if needed,
  // plus common lowercase glyphs for faithful Adafruit GFX preview).
  // Each glyph is 5 column bytes (LSB = top row, bit 6 = bottom row).
  const FONT_5X7 = {
    ' ': [0x00, 0x00, 0x00, 0x00, 0x00],
    '!': [0x00, 0x00, 0x5f, 0x00, 0x00],
    '"': [0x00, 0x07, 0x00, 0x07, 0x00],
    '#': [0x14, 0x7f, 0x14, 0x7f, 0x14],
    '$': [0x24, 0x2a, 0x7f, 0x2a, 0x12],
    '%': [0x23, 0x13, 0x08, 0x64, 0x62],
    '&': [0x36, 0x49, 0x55, 0x22, 0x50],
    "'": [0x00, 0x05, 0x03, 0x00, 0x00],
    '(': [0x00, 0x1c, 0x22, 0x41, 0x00],
    ')': [0x00, 0x41, 0x22, 0x1c, 0x00],
    '*': [0x14, 0x08, 0x3e, 0x08, 0x14],
    '+': [0x08, 0x08, 0x3e, 0x08, 0x08],
    ',': [0x00, 0x50, 0x30, 0x00, 0x00],
    '-': [0x08, 0x08, 0x08, 0x08, 0x08],
    '.': [0x00, 0x60, 0x60, 0x00, 0x00],
    '/': [0x20, 0x10, 0x08, 0x04, 0x02],
    '0': [0x3e, 0x51, 0x49, 0x45, 0x3e],
    '1': [0x00, 0x42, 0x7f, 0x40, 0x00],
    '2': [0x42, 0x61, 0x51, 0x49, 0x46],
    '3': [0x21, 0x41, 0x45, 0x4b, 0x31],
    '4': [0x18, 0x14, 0x12, 0x7f, 0x10],
    '5': [0x27, 0x45, 0x45, 0x45, 0x39],
    '6': [0x3c, 0x4a, 0x49, 0x49, 0x30],
    '7': [0x01, 0x71, 0x09, 0x05, 0x03],
    '8': [0x36, 0x49, 0x49, 0x49, 0x36],
    '9': [0x06, 0x49, 0x49, 0x29, 0x1e],
    ':': [0x00, 0x36, 0x36, 0x00, 0x00],
    ';': [0x00, 0x56, 0x36, 0x00, 0x00],
    '<': [0x08, 0x14, 0x22, 0x41, 0x00],
    '=': [0x14, 0x14, 0x14, 0x14, 0x14],
    '>': [0x00, 0x41, 0x22, 0x14, 0x08],
    '?': [0x02, 0x01, 0x51, 0x09, 0x06],
    '@': [0x32, 0x49, 0x79, 0x41, 0x3e],
    'A': [0x7e, 0x11, 0x11, 0x11, 0x7e],
    'B': [0x7f, 0x49, 0x49, 0x49, 0x36],
    'C': [0x3e, 0x41, 0x41, 0x41, 0x22],
    'D': [0x7f, 0x41, 0x41, 0x22, 0x1c],
    'E': [0x7f, 0x49, 0x49, 0x49, 0x41],
    'F': [0x7f, 0x09, 0x09, 0x09, 0x01],
    'G': [0x3e, 0x41, 0x49, 0x49, 0x7a],
    'H': [0x7f, 0x08, 0x08, 0x08, 0x7f],
    'I': [0x00, 0x41, 0x7f, 0x41, 0x00],
    'J': [0x20, 0x40, 0x41, 0x3f, 0x01],
    'K': [0x7f, 0x08, 0x14, 0x22, 0x41],
    'L': [0x7f, 0x40, 0x40, 0x40, 0x40],
    'M': [0x7f, 0x02, 0x0c, 0x02, 0x7f],
    'N': [0x7f, 0x04, 0x08, 0x10, 0x7f],
    'O': [0x3e, 0x41, 0x41, 0x41, 0x3e],
    'P': [0x7f, 0x09, 0x09, 0x09, 0x06],
    'Q': [0x3e, 0x41, 0x51, 0x21, 0x5e],
    'R': [0x7f, 0x09, 0x19, 0x29, 0x46],
    'S': [0x46, 0x49, 0x49, 0x49, 0x31],
    'T': [0x01, 0x01, 0x7f, 0x01, 0x01],
    'U': [0x3f, 0x40, 0x40, 0x40, 0x3f],
    'V': [0x1f, 0x20, 0x40, 0x20, 0x1f],
    'W': [0x3f, 0x40, 0x38, 0x40, 0x3f],
    'X': [0x63, 0x14, 0x08, 0x14, 0x63],
    'Y': [0x07, 0x08, 0x70, 0x08, 0x07],
    'Z': [0x61, 0x51, 0x49, 0x45, 0x43],
    '[': [0x00, 0x7f, 0x41, 0x41, 0x00],
    '\\': [0x02, 0x04, 0x08, 0x10, 0x20],
    ']': [0x00, 0x41, 0x41, 0x7f, 0x00],
    '^': [0x04, 0x02, 0x01, 0x02, 0x04],
    '_': [0x40, 0x40, 0x40, 0x40, 0x40],
    'a': [0x20, 0x54, 0x54, 0x54, 0x78],
    'b': [0x7f, 0x48, 0x44, 0x44, 0x38],
    'c': [0x38, 0x44, 0x44, 0x44, 0x20],
    'd': [0x38, 0x44, 0x44, 0x48, 0x7f],
    'e': [0x38, 0x54, 0x54, 0x54, 0x18],
    'f': [0x08, 0x7e, 0x09, 0x01, 0x02],
    'g': [0x0c, 0x52, 0x52, 0x52, 0x3e],
    'h': [0x7f, 0x08, 0x04, 0x04, 0x78],
    'i': [0x00, 0x44, 0x7d, 0x40, 0x00],
    'j': [0x20, 0x40, 0x44, 0x3d, 0x00],
    'k': [0x7f, 0x10, 0x28, 0x44, 0x00],
    'l': [0x00, 0x41, 0x7f, 0x40, 0x00],
    'm': [0x7c, 0x04, 0x18, 0x04, 0x78],
    'n': [0x7c, 0x08, 0x04, 0x04, 0x78],
    'o': [0x38, 0x44, 0x44, 0x44, 0x38],
    'p': [0x7c, 0x14, 0x14, 0x14, 0x08],
    'q': [0x08, 0x14, 0x14, 0x18, 0x7c],
    'r': [0x7c, 0x08, 0x04, 0x04, 0x08],
    's': [0x48, 0x54, 0x54, 0x54, 0x20],
    't': [0x04, 0x3f, 0x44, 0x40, 0x20],
    'u': [0x3c, 0x40, 0x40, 0x20, 0x7c],
    'v': [0x1c, 0x20, 0x40, 0x20, 0x1c],
    'w': [0x3c, 0x40, 0x30, 0x40, 0x3c],
    'x': [0x44, 0x28, 0x10, 0x28, 0x44],
    'y': [0x0c, 0x50, 0x50, 0x50, 0x3c],
    'z': [0x44, 0x64, 0x54, 0x4c, 0x44],
  };

  class PicoNokia5110Extension {
    constructor() {
      this.vm = Scratch.vm;
      this.runtime = this.vm.runtime;
      this.renderer = this.vm.renderer;

      // 84x48 monochrome framebuffer (0 = white/off, 1 = black/on)
      this.framebuffer = new Uint8Array(LCD_WIDTH * LCD_HEIGHT);

      // Offscreen 84x48 canvas rendered onto the TurboWarp stage
      this.canvas = document.createElement('canvas');
      this.canvas.width = LCD_WIDTH;
      this.canvas.height = LCD_HEIGHT;
      this.ctx = this.canvas.getContext('2d');
      this.ctx.imageSmoothingEnabled = false;

      this.skinId = null;
      this.drawableId = null;

      // Simulated Pico hardware state
      this.ledOn = false;
      this.bootTimeMs = performance.now();
      this.potNorm = 0.5; // 0.0 (top) .. 1.0 (bottom)
      this.buttonDown = false;
      this.prevButtonDown = false;

      // Web Audio API square-wave piezo synthesizer
      this.audioCtx = null;
      this.oscillator = null;
      this.gainNode = null;
      this.toneTimeout = null;

      this._setupStageSize();
      this._ensureDrawable();
      this._bindSimulatorInputs();
      this._bindSpriteDropdownInterceptor();
      this.clearScreen();
      this.updateDisplay();

      if (this.runtime) {
        this.runtime.on('PROJECT_START', () => {
          this.bootTimeMs = performance.now();
          this.stopTone();
          this._setupStageSize();
          this._ensureDrawable();
        });
        this.runtime.on('PROJECT_STOP_ALL', () => {
          this.stopTone();
        });
      }
    }

    _setupStageSize() {
      if (this.vm && typeof this.vm.setStageSize === 'function') {
        this.vm.setStageSize(LCD_WIDTH, LCD_HEIGHT);
      }
    }

    _ensureDrawable() {
      if (!this.renderer) return;
      if (this.skinId === null) {
        this.skinId = this.renderer.createBitmapSkin(this.canvas, 1, [
          LCD_WIDTH / 2,
          LCD_HEIGHT / 2,
        ]);
      }
      if (this.drawableId === null) {
        this.drawableId = this.renderer.createDrawable('pen');
        this.renderer.updateDrawableSkinId(this.drawableId, this.skinId);
        this.renderer.updateDrawablePosition(this.drawableId, [0, 0]);
        this.renderer.updateDrawableVisible(this.drawableId, true);
      }

      // Scale automatically if stage size differs from 84x48
      const stageW = this.runtime.stageWidth || LCD_WIDTH;
      const stageH = this.runtime.stageHeight || LCD_HEIGHT;
      const scaleX = (stageW / LCD_WIDTH) * 100;
      const scaleY = (stageH / LCD_HEIGHT) * 100;
      this.renderer.updateDrawableScale(this.drawableId, [scaleX, scaleY]);
    }

    _bindSimulatorInputs() {
      // Keyboard support for button (Space) and potentiometer nudge (Up/Down)
      window.addEventListener('keydown', (e) => {
        if (e.code === 'Space') {
          this.buttonDown = true;
        } else if (e.code === 'ArrowUp') {
          this.potNorm = Math.max(0, this.potNorm - 0.05);
        } else if (e.code === 'ArrowDown') {
          this.potNorm = Math.min(1, this.potNorm + 0.05);
        }
      });

      window.addEventListener('keyup', (e) => {
        if (e.code === 'Space') {
          this.buttonDown = false;
        }
      });
    }

    _readNumericInput(blocks, parentBlock, inputName, fallback) {
      const inp = parentBlock && parentBlock.inputs && parentBlock.inputs[inputName];
      if (!inp) return fallback;
      const childId = inp.block || inp.shadow;
      if (!childId) return fallback;
      const child = blocks.getBlock(childId);
      if (!child || !child.fields) return fallback;
      const numField = child.fields.NUM || child.fields.TEXT || Object.values(child.fields)[0];
      if (!numField) return fallback;
      const parsed = Number(numField.value);
      return Number.isFinite(parsed) && parsed > 0 ? parsed : fallback;
    }

    _bindSpriteDropdownInterceptor() {
      // Intercept clicks on the SPRITE dropdown of any drawSprite block in the workspace
      // and open the interactive W x H pixel-grid editor.
      document.addEventListener(
        'pointerdown',
        (e) => {
          const gEl = e.target && e.target.closest ? e.target.closest('g[data-id]') : null;
          if (!gEl) return;

          const target = this.vm && this.vm.editingTarget;
          if (!target || !target.blocks) return;
          const blocks = target.blocks;
          const clickedId = gEl.getAttribute('data-id');
          const clickedBlock = blocks.getBlock(clickedId);
          if (!clickedBlock) return;

          if (clickedBlock.opcode === 'piconokia5110_menu_spriteMenu' && clickedBlock.parent) {
            const parentBlock = blocks.getBlock(clickedBlock.parent);
            if (parentBlock && parentBlock.opcode === 'piconokia5110_drawSprite') {
              e.stopPropagation();
              e.preventDefault();

              const wid = Math.max(
                1,
                Math.min(LCD_WIDTH, Math.round(this._readNumericInput(blocks, parentBlock, 'WID', 8)))
              );
              const len = Math.max(
                1,
                Math.min(LCD_HEIGHT, Math.round(this._readNumericInput(blocks, parentBlock, 'LEN', 8)))
              );
              const fieldKey = Object.keys(clickedBlock.fields || {})[0];
              const currentVal = fieldKey ? clickedBlock.fields[fieldKey].value : PRESET_SMILEY;

              this._openSpriteEditorModal(wid, len, currentVal, (newEncoded) => {
                if (fieldKey) {
                  clickedBlock.fields[fieldKey].value = newEncoded;
                  if (typeof this.vm.emitWorkspaceUpdate === 'function') {
                    this.vm.emitWorkspaceUpdate();
                  }
                }
              });
            }
          }
        },
        true
      );
    }

    _openSpriteEditorModal(w, h, currentSpriteStr, onSave) {
      // Remove any previously open editor modal
      const existing = document.getElementById('pico-nokia-sprite-editor-overlay');
      if (existing) existing.remove();

      const decoded = decodeSpriteBits(currentSpriteStr, w, h);
      const bits = decoded.bits;

      const overlay = document.createElement('div');
      overlay.id = 'pico-nokia-sprite-editor-overlay';
      Object.assign(overlay.style, {
        position: 'fixed',
        inset: '0',
        background: 'rgba(0, 0, 0, 0.55)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: '999999',
        fontFamily: 'system-ui, -apple-system, sans-serif',
      });

      const modal = document.createElement('div');
      Object.assign(modal.style, {
        background: '#1e241b',
        color: '#e8f5d6',
        border: '2px solid #9cb86c',
        borderRadius: '10px',
        padding: '14px 16px',
        boxShadow: '0 14px 40px rgba(0,0,0,0.55)',
        maxWidth: '92vw',
        maxHeight: '92vh',
        display: 'flex',
        flexDirection: 'column',
        gap: '10px',
        userSelect: 'none',
      });

      const header = document.createElement('div');
      Object.assign(header.style, {
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        gap: '12px',
      });
      const title = document.createElement('div');
      title.textContent = `Nokia 5110 Sprite Editor (${w} × ${h})`;
      title.style.fontWeight = '700';
      title.style.fontSize = '14px';
      header.appendChild(title);

      const hint = document.createElement('div');
      hint.textContent = 'Click or drag pixels to flip Black / White';
      hint.style.fontSize = '11px';
      hint.style.opacity = '0.8';
      header.appendChild(hint);
      modal.appendChild(header);

      // Compute comfortable cell size so large sprites still fit on screen
      const maxGridW = Math.min(window.innerWidth * 0.78, 520);
      const maxGridH = Math.min(window.innerHeight * 0.62, 420);
      const cellSize = Math.max(8, Math.min(32, Math.floor(Math.min(maxGridW / w, maxGridH / h))));

      const gridWrap = document.createElement('div');
      Object.assign(gridWrap.style, {
        overflow: 'auto',
        alignSelf: 'center',
        padding: '6px',
        background: '#141912',
        borderRadius: '6px',
        border: '1px solid #3c4d32',
      });

      const grid = document.createElement('div');
      Object.assign(grid.style, {
        display: 'grid',
        gridTemplateColumns: `repeat(${w}, ${cellSize}px)`,
        gridTemplateRows: `repeat(${h}, ${cellSize}px)`,
        gap: '1px',
        background: '#5e7340',
      });

      const cells = [];
      let isDragging = false;
      let dragPaintVal = 1;

      const refreshCell = (idx) => {
        cells[idx].style.background = bits[idx] ? LCD_FG_COLOR : LCD_BG_COLOR;
      };

      const refreshAllCells = () => {
        for (let i = 0; i < bits.length; i++) refreshCell(i);
      };

      for (let idx = 0; idx < w * h; idx++) {
        const cell = document.createElement('div');
        Object.assign(cell.style, {
          width: `${cellSize}px`,
          height: `${cellSize}px`,
          background: bits[idx] ? LCD_FG_COLOR : LCD_BG_COLOR,
          cursor: 'pointer',
          boxSizing: 'border-box',
        });

        cell.addEventListener('pointerdown', (ev) => {
          ev.preventDefault();
          isDragging = true;
          dragPaintVal = bits[idx] ? 0 : 1;
          bits[idx] = dragPaintVal;
          refreshCell(idx);
        });

        cell.addEventListener('pointerenter', () => {
          if (!isDragging) return;
          bits[idx] = dragPaintVal;
          refreshCell(idx);
        });

        cells.push(cell);
        grid.appendChild(cell);
      }

      const stopDrag = () => {
        isDragging = false;
      };
      window.addEventListener('pointerup', stopDrag);

      gridWrap.appendChild(grid);
      modal.appendChild(gridWrap);

      const makeBtn = (label, bg, fg, onClick) => {
        const btn = document.createElement('button');
        btn.textContent = label;
        Object.assign(btn.style, {
          background: bg,
          color: fg,
          border: 'none',
          borderRadius: '6px',
          padding: '6px 11px',
          fontSize: '12px',
          fontWeight: '600',
          cursor: 'pointer',
        });
        btn.addEventListener('click', onClick);
        return btn;
      };

      const actions = document.createElement('div');
      Object.assign(actions.style, {
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'space-between',
        gap: '8px',
        marginTop: '2px',
      });

      const leftTools = document.createElement('div');
      Object.assign(leftTools.style, { display: 'flex', gap: '6px', flexWrap: 'wrap' });

      leftTools.appendChild(
        makeBtn('Clear', '#34402e', '#e8f5d6', () => {
          bits.fill(0);
          refreshAllCells();
        })
      );
      leftTools.appendChild(
        makeBtn('Invert', '#34402e', '#e8f5d6', () => {
          for (let i = 0; i < bits.length; i++) bits[i] = bits[i] ? 0 : 1;
          refreshAllCells();
        })
      );
      leftTools.appendChild(
        makeBtn('Smiley', '#34402e', '#e8f5d6', () => {
          const p = decodeSpriteBits(PRESET_SMILEY, w, h);
          bits.set(p.bits);
          refreshAllCells();
        })
      );
      leftTools.appendChild(
        makeBtn('Heart', '#34402e', '#e8f5d6', () => {
          const p = decodeSpriteBits(PRESET_HEART, w, h);
          bits.set(p.bits);
          refreshAllCells();
        })
      );

      const rightTools = document.createElement('div');
      Object.assign(rightTools.style, { display: 'flex', gap: '6px' });

      const closeModal = () => {
        window.removeEventListener('pointerup', stopDrag);
        overlay.remove();
      };

      rightTools.appendChild(
        makeBtn('Cancel', '#444', '#fff', () => {
          closeModal();
        })
      );
      rightTools.appendChild(
        makeBtn('Save Sprite', '#6ea84f', '#0f1a0a', () => {
          const encoded = encodeSpriteBits(w, h, bits);
          closeModal();
          onSave(encoded);
        })
      );

      actions.appendChild(leftTools);
      actions.appendChild(rightTools);
      modal.appendChild(actions);

      overlay.addEventListener('pointerdown', (ev) => {
        if (ev.target === overlay) closeModal();
      });

      overlay.appendChild(modal);
      document.body.appendChild(overlay);
    }

    getSpriteMenuItems() {
      const items = new Set([PRESET_SMILEY, PRESET_HEART, PRESET_BLANK]);
      // Preserve every custom sprite string currently stored on any drawSprite block
      if (this.runtime && Array.isArray(this.runtime.targets)) {
        for (const target of this.runtime.targets) {
          const allBlocks = target && target.blocks && target.blocks._blocks;
          if (!allBlocks) continue;
          for (const id of Object.keys(allBlocks)) {
            const b = allBlocks[id];
            if (b && b.opcode === 'piconokia5110_menu_spriteMenu' && b.fields) {
              const field = Object.values(b.fields)[0];
              if (field && typeof field.value === 'string' && field.value.length > 0) {
                items.add(field.value);
              }
            }
          }
        }
      }
      return Array.from(items).map((val) => {
        const sizeLabel = val.split(':')[0] || 'sprite';
        const shortHex = (val.split(':')[1] || '').slice(0, 6);
        return {
          text: `${sizeLabel} [${shortHex || 'edit'}]`,
          value: val,
        };
      });
    }

    _readMousePotAndButton() {
      const mouse = this.runtime && this.runtime.ioDevices && this.runtime.ioDevices.mouse;
      if (!mouse) return;
      const stageH = this.runtime.stageHeight || LCD_HEIGHT;
      const scratchY = mouse.getScratchY();
      if (Number.isFinite(scratchY)) {
        // Scratch Y: +stageH/2 (top) .. -stageH/2 (bottom) -> Pot: 0.0 (top) .. 1.0 (bottom)
        const norm = (stageH / 2 - scratchY) / stageH;
        this.potNorm = Math.max(0, Math.min(1, norm));
      }
    }

    _isButtonCurrentlyDown() {
      const mouse = this.runtime && this.runtime.ioDevices && this.runtime.ioDevices.mouse;
      const mouseDown = mouse ? Boolean(mouse.getIsDown()) : false;
      return this.buttonDown || mouseDown;
    }

    // ------------------------------------------------------------------------
    // Low-level 84x48 Framebuffer Primitives (Top-left = 0, 0)
    // ------------------------------------------------------------------------
    _setPixelRaw(x, y, isBlack) {
      const ix = Math.round(x);
      const iy = Math.round(y);
      if (ix < 0 || ix >= LCD_WIDTH || iy < 0 || iy >= LCD_HEIGHT) return;
      this.framebuffer[iy * LCD_WIDTH + ix] = isBlack ? 1 : 0;
    }

    _isBlackColor(color) {
      return String(color).toLowerCase() !== 'white';
    }

    // ------------------------------------------------------------------------
    // TurboWarp Extension Metadata
    // ------------------------------------------------------------------------
    getInfo() {
      return {
        id: 'piconokia5110',
        name: 'Pico Nokia 5110',
        color1: '#4b7a38',
        color2: '#395e2a',
        color3: '#2a461f',
        blocks: [
          {
            blockType: Scratch.BlockType.LABEL,
            text: 'Nokia 5110 LCD (84x48, top-left 0,0)',
          },
          {
            opcode: 'clearScreen',
            blockType: Scratch.BlockType.COMMAND,
            text: 'clear screen',
          },
          {
            opcode: 'updateDisplay',
            blockType: Scratch.BlockType.COMMAND,
            text: 'update display',
          },
          {
            opcode: 'drawPixel',
            blockType: Scratch.BlockType.COMMAND,
            text: 'draw pixel x [X] y [Y] color [COLOR]',
            arguments: {
              X: { type: Scratch.ArgumentType.NUMBER, defaultValue: 42 },
              Y: { type: Scratch.ArgumentType.NUMBER, defaultValue: 24 },
              COLOR: { type: Scratch.ArgumentType.STRING, menu: 'colors', defaultValue: 'black' },
            },
          },
          {
            opcode: 'drawLine',
            blockType: Scratch.BlockType.COMMAND,
            text: 'draw line x1 [X1] y1 [Y1] x2 [X2] y2 [Y2] color [COLOR]',
            arguments: {
              X1: { type: Scratch.ArgumentType.NUMBER, defaultValue: 0 },
              Y1: { type: Scratch.ArgumentType.NUMBER, defaultValue: 0 },
              X2: { type: Scratch.ArgumentType.NUMBER, defaultValue: 83 },
              Y2: { type: Scratch.ArgumentType.NUMBER, defaultValue: 47 },
              COLOR: { type: Scratch.ArgumentType.STRING, menu: 'colors', defaultValue: 'black' },
            },
          },
          {
            opcode: 'drawRect',
            blockType: Scratch.BlockType.COMMAND,
            text: 'draw rect x [X] y [Y] w [W] h [H] color [COLOR]',
            arguments: {
              X: { type: Scratch.ArgumentType.NUMBER, defaultValue: 0 },
              Y: { type: Scratch.ArgumentType.NUMBER, defaultValue: 0 },
              W: { type: Scratch.ArgumentType.NUMBER, defaultValue: 84 },
              H: { type: Scratch.ArgumentType.NUMBER, defaultValue: 48 },
              COLOR: { type: Scratch.ArgumentType.STRING, menu: 'colors', defaultValue: 'black' },
            },
          },
          {
            opcode: 'fillRect',
            blockType: Scratch.BlockType.COMMAND,
            text: 'fill rect x [X] y [Y] w [W] h [H] color [COLOR]',
            arguments: {
              X: { type: Scratch.ArgumentType.NUMBER, defaultValue: 10 },
              Y: { type: Scratch.ArgumentType.NUMBER, defaultValue: 10 },
              W: { type: Scratch.ArgumentType.NUMBER, defaultValue: 12 },
              H: { type: Scratch.ArgumentType.NUMBER, defaultValue: 8 },
              COLOR: { type: Scratch.ArgumentType.STRING, menu: 'colors', defaultValue: 'black' },
            },
          },
          {
            opcode: 'drawCircle',
            blockType: Scratch.BlockType.COMMAND,
            text: 'draw circle x [X] y [Y] r [R] color [COLOR]',
            arguments: {
              X: { type: Scratch.ArgumentType.NUMBER, defaultValue: 42 },
              Y: { type: Scratch.ArgumentType.NUMBER, defaultValue: 24 },
              R: { type: Scratch.ArgumentType.NUMBER, defaultValue: 6 },
              COLOR: { type: Scratch.ArgumentType.STRING, menu: 'colors', defaultValue: 'black' },
            },
          },
          {
            opcode: 'fillCircle',
            blockType: Scratch.BlockType.COMMAND,
            text: 'fill circle x [X] y [Y] r [R] color [COLOR]',
            arguments: {
              X: { type: Scratch.ArgumentType.NUMBER, defaultValue: 42 },
              Y: { type: Scratch.ArgumentType.NUMBER, defaultValue: 24 },
              R: { type: Scratch.ArgumentType.NUMBER, defaultValue: 4 },
              COLOR: { type: Scratch.ArgumentType.STRING, menu: 'colors', defaultValue: 'black' },
            },
          },
          {
            opcode: 'drawText',
            blockType: Scratch.BlockType.COMMAND,
            text: 'draw text [TEXT] x [X] y [Y] size [SIZE] color [COLOR]',
            arguments: {
              TEXT: { type: Scratch.ArgumentType.STRING, defaultValue: 'Hello Pico!' },
              X: { type: Scratch.ArgumentType.NUMBER, defaultValue: 4 },
              Y: { type: Scratch.ArgumentType.NUMBER, defaultValue: 4 },
              SIZE: { type: Scratch.ArgumentType.NUMBER, defaultValue: 1 },
              COLOR: { type: Scratch.ArgumentType.STRING, menu: 'colors', defaultValue: 'black' },
            },
          },
          {
            opcode: 'drawSprite',
            blockType: Scratch.BlockType.COMMAND,
            text: 'draw sprite [SPRITE] with length [LEN] and width [WID] at x [X] y [Y]',
            arguments: {
              SPRITE: {
                type: Scratch.ArgumentType.STRING,
                menu: 'spriteMenu',
                defaultValue: PRESET_SMILEY,
              },
              LEN: { type: Scratch.ArgumentType.NUMBER, defaultValue: 8 },
              WID: { type: Scratch.ArgumentType.NUMBER, defaultValue: 8 },
              X: { type: Scratch.ArgumentType.NUMBER, defaultValue: 10 },
              Y: { type: Scratch.ArgumentType.NUMBER, defaultValue: 10 },
            },
          },
          {
            opcode: 'screenWidth',
            blockType: Scratch.BlockType.REPORTER,
            text: 'screen width',
          },
          {
            opcode: 'screenHeight',
            blockType: Scratch.BlockType.REPORTER,
            text: 'screen height',
          },
          {
            opcode: 'pixelIsBlack',
            blockType: Scratch.BlockType.BOOLEAN,
            text: 'pixel x [X] y [Y] is black?',
            arguments: {
              X: { type: Scratch.ArgumentType.NUMBER, defaultValue: 42 },
              Y: { type: Scratch.ArgumentType.NUMBER, defaultValue: 24 },
            },
          },
          '---',
          {
            blockType: Scratch.BlockType.LABEL,
            text: 'Inputs: Potentiometer (GP27) & Button (GP14)',
          },
          {
            opcode: 'potPercent',
            blockType: Scratch.BlockType.REPORTER,
            text: 'potentiometer (0-100)',
          },
          {
            opcode: 'potMapped',
            blockType: Scratch.BlockType.REPORTER,
            text: 'potentiometer mapped [MIN] to [MAX]',
            arguments: {
              MIN: { type: Scratch.ArgumentType.NUMBER, defaultValue: 1 },
              MAX: { type: Scratch.ArgumentType.NUMBER, defaultValue: 35 },
            },
          },
          {
            opcode: 'potRaw',
            blockType: Scratch.BlockType.REPORTER,
            text: 'potentiometer raw (0-4095)',
          },
          {
            opcode: 'buttonPressed',
            blockType: Scratch.BlockType.BOOLEAN,
            text: 'button pressed?',
          },
          {
            opcode: 'whenButtonPressed',
            blockType: Scratch.BlockType.HAT,
            text: 'when button pressed',
          },
          '---',
          {
            blockType: Scratch.BlockType.LABEL,
            text: 'Piezo (GP11), LED (GP25) & Timing',
          },
          {
            opcode: 'playToneDuration',
            blockType: Scratch.BlockType.COMMAND,
            text: 'play tone [FREQ] Hz for [MS] ms',
            arguments: {
              FREQ: { type: Scratch.ArgumentType.NUMBER, defaultValue: 880 },
              MS: { type: Scratch.ArgumentType.NUMBER, defaultValue: 100 },
            },
          },
          {
            opcode: 'playTone',
            blockType: Scratch.BlockType.COMMAND,
            text: 'play tone [FREQ] Hz',
            arguments: {
              FREQ: { type: Scratch.ArgumentType.NUMBER, defaultValue: 440 },
            },
          },
          {
            opcode: 'stopTone',
            blockType: Scratch.BlockType.COMMAND,
            text: 'stop tone',
          },
          {
            opcode: 'setLed',
            blockType: Scratch.BlockType.COMMAND,
            text: 'set Pico LED [STATE]',
            arguments: {
              STATE: { type: Scratch.ArgumentType.STRING, menu: 'ledStates', defaultValue: 'on' },
            },
          },
          {
            opcode: 'uptimeMs',
            blockType: Scratch.BlockType.REPORTER,
            text: 'uptime (ms)',
          },
        ],
        menus: {
          colors: {
            acceptReporters: true,
            items: ['black', 'white'],
          },
          ledStates: {
            acceptReporters: true,
            items: ['on', 'off'],
          },
          spriteMenu: {
            acceptReporters: true,
            items: 'getSpriteMenuItems',
          },
        },
      };
    }

    // ------------------------------------------------------------------------
    // LCD Blocks
    // ------------------------------------------------------------------------
    clearScreen() {
      this.framebuffer.fill(0);
    }

    updateDisplay() {
      this._ensureDrawable();
      this.ctx.fillStyle = LCD_BG_COLOR;
      this.ctx.fillRect(0, 0, LCD_WIDTH, LCD_HEIGHT);

      this.ctx.fillStyle = LCD_FG_COLOR;
      for (let y = 0; y < LCD_HEIGHT; y++) {
        const row = y * LCD_WIDTH;
        for (let x = 0; x < LCD_WIDTH; x++) {
          if (this.framebuffer[row + x]) {
            this.ctx.fillRect(x, y, 1, 1);
          }
        }
      }

      if (this.renderer && this.skinId !== null) {
        this.renderer.updateBitmapSkin(this.skinId, this.canvas, 1, [
          LCD_WIDTH / 2,
          LCD_HEIGHT / 2,
        ]);
        if (this.runtime && typeof this.runtime.requestRedraw === 'function') {
          this.runtime.requestRedraw();
        }
      }
    }

    drawPixel(args) {
      this._setPixelRaw(Number(args.X), Number(args.Y), this._isBlackColor(args.COLOR));
    }

    drawLine(args) {
      let x0 = Math.round(Number(args.X1));
      let y0 = Math.round(Number(args.Y1));
      const x1 = Math.round(Number(args.X2));
      const y1 = Math.round(Number(args.Y2));
      const isBlack = this._isBlackColor(args.COLOR);

      const dx = Math.abs(x1 - x0);
      const dy = Math.abs(y1 - y0);
      const sx = x0 < x1 ? 1 : -1;
      const sy = y0 < y1 ? 1 : -1;
      let err = dx - dy;

      while (true) {
        this._setPixelRaw(x0, y0, isBlack);
        if (x0 === x1 && y0 === y1) break;
        const e2 = 2 * err;
        if (e2 > -dy) {
          err -= dy;
          x0 += sx;
        }
        if (e2 < dx) {
          err += dx;
          y0 += sy;
        }
      }
    }

    drawRect(args) {
      const x = Math.round(Number(args.X));
      const y = Math.round(Number(args.Y));
      const w = Math.round(Number(args.W));
      const h = Math.round(Number(args.H));
      const isBlack = this._isBlackColor(args.COLOR);
      if (w <= 0 || h <= 0) return;

      for (let i = 0; i < w; i++) {
        this._setPixelRaw(x + i, y, isBlack);
        this._setPixelRaw(x + i, y + h - 1, isBlack);
      }
      for (let j = 0; j < h; j++) {
        this._setPixelRaw(x, y + j, isBlack);
        this._setPixelRaw(x + w - 1, y + j, isBlack);
      }
    }

    fillRect(args) {
      const x = Math.round(Number(args.X));
      const y = Math.round(Number(args.Y));
      const w = Math.round(Number(args.W));
      const h = Math.round(Number(args.H));
      const isBlack = this._isBlackColor(args.COLOR);
      if (w <= 0 || h <= 0) return;

      for (let j = 0; j < h; j++) {
        for (let i = 0; i < w; i++) {
          this._setPixelRaw(x + i, y + j, isBlack);
        }
      }
    }

    drawCircle(args) {
      const x0 = Math.round(Number(args.X));
      const y0 = Math.round(Number(args.Y));
      const r = Math.round(Number(args.R));
      const isBlack = this._isBlackColor(args.COLOR);
      if (r < 0) return;

      let f = 1 - r;
      let ddF_x = 1;
      let ddF_y = -2 * r;
      let x = 0;
      let y = r;

      this._setPixelRaw(x0, y0 + r, isBlack);
      this._setPixelRaw(x0, y0 - r, isBlack);
      this._setPixelRaw(x0 + r, y0, isBlack);
      this._setPixelRaw(x0 - r, y0, isBlack);

      while (x < y) {
        if (f >= 0) {
          y--;
          ddF_y += 2;
          f += ddF_y;
        }
        x++;
        ddF_x += 2;
        f += ddF_x;

        this._setPixelRaw(x0 + x, y0 + y, isBlack);
        this._setPixelRaw(x0 - x, y0 + y, isBlack);
        this._setPixelRaw(x0 + x, y0 - y, isBlack);
        this._setPixelRaw(x0 - x, y0 - y, isBlack);
        this._setPixelRaw(x0 + y, y0 + x, isBlack);
        this._setPixelRaw(x0 - y, y0 + x, isBlack);
        this._setPixelRaw(x0 + y, y0 - x, isBlack);
        this._setPixelRaw(x0 - y, y0 - x, isBlack);
      }
    }

    fillCircle(args) {
      const x0 = Math.round(Number(args.X));
      const y0 = Math.round(Number(args.Y));
      const r = Math.round(Number(args.R));
      const isBlack = this._isBlackColor(args.COLOR);
      if (r < 0) return;

      for (let dy = -r; dy <= r; dy++) {
        for (let dx = -r; dx <= r; dx++) {
          if (dx * dx + dy * dy <= r * r) {
            this._setPixelRaw(x0 + dx, y0 + dy, isBlack);
          }
        }
      }
    }

    drawText(args) {
      const text = String(args.TEXT);
      let cursorX = Math.round(Number(args.X));
      const cursorY = Math.round(Number(args.Y));
      const size = Math.max(1, Math.round(Number(args.SIZE) || 1));
      const isBlack = this._isBlackColor(args.COLOR);

      for (let i = 0; i < text.length; i++) {
        const ch = text[i];
        const glyph = FONT_5X7[ch] || FONT_5X7[ch.toUpperCase()] || FONT_5X7['?'];
        for (let col = 0; col < 5; col++) {
          const bits = glyph[col];
          for (let row = 0; row < 7; row++) {
            if (bits & (1 << row)) {
              for (let sy = 0; sy < size; sy++) {
                for (let sx = 0; sx < size; sx++) {
                  this._setPixelRaw(cursorX + col * size + sx, cursorY + row * size + sy, isBlack);
                }
              }
            }
          }
        }
        cursorX += 6 * size;
      }
    }

    drawSprite(args) {
      const len = Math.max(1, Math.min(LCD_HEIGHT, Math.round(Number(args.LEN) || 8)));
      const wid = Math.max(1, Math.min(LCD_WIDTH, Math.round(Number(args.WID) || 8)));
      const topLeftX = Math.round(Number(args.X));
      const topLeftY = Math.round(Number(args.Y));
      const decoded = decodeSpriteBits(args.SPRITE, wid, len);

      for (let row = 0; row < decoded.h; row++) {
        for (let col = 0; col < decoded.w; col++) {
          const isBlack = decoded.bits[row * decoded.w + col] === 1;
          this._setPixelRaw(topLeftX + col, topLeftY + row, isBlack);
        }
      }
    }

    screenWidth() {
      return LCD_WIDTH;
    }

    screenHeight() {
      return LCD_HEIGHT;
    }

    pixelIsBlack(args) {
      const ix = Math.round(Number(args.X));
      const iy = Math.round(Number(args.Y));
      if (ix < 0 || ix >= LCD_WIDTH || iy < 0 || iy >= LCD_HEIGHT) return false;
      return this.framebuffer[iy * LCD_WIDTH + ix] === 1;
    }

    // ------------------------------------------------------------------------
    // Input Blocks (Potentiometer GP27 & Button GP14)
    // ------------------------------------------------------------------------
    potPercent() {
      this._readMousePotAndButton();
      return Math.round(this.potNorm * 100);
    }

    potMapped(args) {
      this._readMousePotAndButton();
      const minVal = Number(args.MIN);
      const maxVal = Number(args.MAX);
      return minVal + this.potNorm * (maxVal - minVal);
    }

    potRaw() {
      this._readMousePotAndButton();
      return Math.round(this.potNorm * 4095);
    }

    buttonPressed() {
      return this._isButtonCurrentlyDown();
    }

    whenButtonPressed() {
      const down = this._isButtonCurrentlyDown();
      const risingEdge = down && !this.prevButtonDown;
      this.prevButtonDown = down;
      return risingEdge;
    }

    // ------------------------------------------------------------------------
    // Piezo (GP11), LED (GP25) & Timing Blocks
    // ------------------------------------------------------------------------
    _ensureAudio() {
      if (!this.audioCtx) {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (AudioCtx) {
          this.audioCtx = new AudioCtx();
        }
      }
      if (this.audioCtx && this.audioCtx.state === 'suspended') {
        this.audioCtx.resume();
      }
    }

    playTone(args) {
      const freq = Math.max(0, Number(args.FREQ));
      if (this.toneTimeout) {
        clearTimeout(this.toneTimeout);
        this.toneTimeout = null;
      }
      if (freq <= 0) {
        this.stopTone();
        return;
      }

      this._ensureAudio();
      if (!this.audioCtx) return;

      if (!this.oscillator) {
        this.oscillator = this.audioCtx.createOscillator();
        this.gainNode = this.audioCtx.createGain();
        this.oscillator.type = 'square';
        this.gainNode.gain.value = 0.06;
        this.oscillator.connect(this.gainNode);
        this.gainNode.connect(this.audioCtx.destination);
        this.oscillator.start();
      }
      this.oscillator.frequency.setValueAtTime(freq, this.audioCtx.currentTime);
    }

    playToneDuration(args) {
      const freq = Math.max(0, Number(args.FREQ));
      const ms = Math.max(0, Number(args.MS));
      this.playTone({ FREQ: freq });
      if (ms > 0) {
        this.toneTimeout = setTimeout(() => {
          this.stopTone();
        }, ms);
      }
    }

    stopTone() {
      if (this.toneTimeout) {
        clearTimeout(this.toneTimeout);
        this.toneTimeout = null;
      }
      if (this.oscillator) {
        try {
          this.oscillator.stop();
          this.oscillator.disconnect();
        } catch (_) {}
        this.oscillator = null;
      }
      if (this.gainNode) {
        try {
          this.gainNode.disconnect();
        } catch (_) {}
        this.gainNode = null;
      }
    }

    setLed(args) {
      this.ledOn = String(args.STATE).toLowerCase() === 'on';
    }

    uptimeMs() {
      return Math.floor(performance.now() - this.bootTimeMs);
    }
  }

  Scratch.extensions.register(new PicoNokia5110Extension());
})(Scratch);
