/*
  standup_pouch_dieline.jsx — Parameterized Adobe Illustrator Stand-Up Pouch Builder
  Part of Art Director Studio (skills/ad-packaging/scripts/)

  Reads JSON configuration from path stored in environment variable ADS_POUCH_CONFIG
  (or adjacent pouch_spec.json) and generates:
    - Multi-layer 1:1 mm editable .ai master (live TextFrames, locked overprint dielines,
      spot color swatches, native Bezier graphics, deterministic vector EAN-13 & QR)
    - Press-Ready .pdf with embedded fonts
    - Presentation preview PNG
    - Dieline-free uv_front.png & uv_back.png for 3D Blender pouch rendering

  ExtendScript ES3-compatible (no const/let/arrow functions).
*/

(function () {
  var MM = 2.834645669291339; // 1 mm in pt

  function parseJSON(str) {
    return eval("(" + str + ")");
  }

  function readTextFile(path) {
    var f = new File(path);
    if (!f.exists) {
      throw new Error("Config file not found: " + path);
    }
    f.encoding = "UTF-8";
    f.open("r");
    var txt = f.read();
    f.close();
    return txt;
  }

  function hexToRGB(hex) {
    var h = hex.replace("#", "");
    var c = new RGBColor();
    c.red = parseInt(h.substr(0, 2), 16);
    c.green = parseInt(h.substr(2, 2), 16);
    c.blue = parseInt(h.substr(4, 2), 16);
    return c;
  }

  function makeCMYK(c, m, y, k) {
    var col = new CMYKColor();
    col.cyan = c;
    col.magenta = m;
    col.yellow = y;
    col.black = k;
    return col;
  }

  function makeSpot(doc, name, c, m, y, k, tintVal) {
    var spot;
    try {
      spot = doc.spots.getByName(name);
    } catch (e) {
      spot = doc.spots.add();
      spot.name = name;
      spot.colorType = ColorModel.SPOT;
      spot.color = makeCMYK(c, m, y, k);
    }
    var sc = new SpotColor();
    sc.spot = spot;
    sc.tint = (tintVal !== undefined) ? tintVal : 100;
    return sc;
  }

  function unlockAll(container) {
    for (var i = 0; i < container.layers.length; i++) {
      var lyr = container.layers[i];
      lyr.locked = false;
      lyr.visible = true;
      if (lyr.layers && lyr.layers.length > 0) {
        unlockAll(lyr);
      }
    }
  }

  function findFont(candidates) {
    for (var i = 0; i < candidates.length; i++) {
      try {
        return app.textFonts.getByName(candidates[i]);
      } catch (e) {}
    }
    return app.textFonts[0];
  }

  // Illustrator Y-axis increases UPWARD. We pass top-down mm coordinates (xMm, yMm).
  function rectTopDown(layer, xMm, yMm, wMm, hMm, pageHMm) {
    var topPt = (pageHMm - yMm) * MM;
    return layer.pathItems.rectangle(topPt, xMm * MM, wMm * MM, hMm * MM);
  }

  function roundRectTopDown(layer, xMm, yMm, wMm, hMm, rMm, pageHMm) {
    var topPt = (pageHMm - yMm) * MM;
    return layer.pathItems.roundedRectangle(topPt, xMm * MM, wMm * MM, hMm * MM, rMm * MM, rMm * MM);
  }

  function ellipseTopDown(layer, cxMm, cyMm, rxMm, ryMm, pageHMm) {
    var topPt = (pageHMm - (cyMm - ryMm)) * MM;
    var leftPt = (cxMm - rxMm) * MM;
    return layer.pathItems.ellipse(topPt, leftPt, rxMm * 2 * MM, ryMm * 2 * MM);
  }

  function lineTopDown(layer, x1Mm, y1Mm, x2Mm, y2Mm, pageHMm) {
    var p = layer.pathItems.add();
    p.setEntirePath([
      [x1Mm * MM, (pageHMm - y1Mm) * MM],
      [x2Mm * MM, (pageHMm - y2Mm) * MM]
    ]);
    p.stroked = true;
    p.filled = false;
    return p;
  }

  function addText(layer, text, xMm, yMm, sizePt, fontObj, fillCol, pageHMm, align, tracking, leadingPt) {
    var tf = layer.textFrames.add();
    tf.contents = text;
    tf.position = [xMm * MM, (pageHMm - yMm) * MM];
    var tr = tf.textRange;
    tr.characterAttributes.size = sizePt;
    tr.characterAttributes.textFont = fontObj;
    tr.characterAttributes.fillColor = fillCol;
    if (tracking !== undefined && tracking !== null) {
      tr.characterAttributes.tracking = tracking;
    }
    if (leadingPt !== undefined && leadingPt !== null) {
      tr.characterAttributes.autoLeading = false;
      tr.characterAttributes.leading = leadingPt;
    }
    if (align === "center") {
      tr.paragraphAttributes.justification = Justification.CENTER;
    } else if (align === "right") {
      tr.paragraphAttributes.justification = Justification.RIGHT;
    } else {
      tr.paragraphAttributes.justification = Justification.LEFT;
    }
    return tf;
  }

  function drawArcWave(layer, cxMm, cyMm, rxMm, ryMm, startDeg, endDeg, steps, pageHMm, strokeCol, strokeW) {
    var pts = [];
    for (var i = 0; i <= steps; i++) {
      var a = (startDeg + (endDeg - startDeg) * (i / steps)) * Math.PI / 180.0;
      pts.push([(cxMm + rxMm * Math.cos(a)) * MM, (pageHMm - (cyMm + ryMm * Math.sin(a))) * MM]);
    }
    var p = layer.pathItems.add();
    p.setEntirePath(pts);
    p.stroked = true;
    p.filled = false;
    p.strokeColor = strokeCol;
    p.strokeWidth = strokeW;
    return p;
  }

  function drawPolygon(layer, ptsMm, pageHMm, fillCol, strokeCol, strokeW, closed) {
    var pts = [];
    for (var i = 0; i < ptsMm.length; i++) {
      pts.push([ptsMm[i][0] * MM, (pageHMm - ptsMm[i][1]) * MM]);
    }
    var p = layer.pathItems.add();
    p.setEntirePath(pts);
    p.closed = (closed !== false);
    if (fillCol) {
      p.filled = true;
      p.fillColor = fillCol;
    } else {
      p.filled = false;
    }
    if (strokeCol) {
      p.stroked = true;
      p.strokeColor = strokeCol;
      p.strokeWidth = strokeW || 0.5;
    } else {
      p.stroked = false;
    }
    return p;
  }

  function drawQR(layer, matrix, xMm, yMm, sizeMm, pageHMm, col) {
    var n = matrix.length;
    var mod = sizeMm / n;
    for (var r = 0; r < n; r++) {
      var c = 0;
      while (c < n) {
        if (matrix[r][c] === 1) {
          var start = c;
          while (c < n && matrix[r][c] === 1) c++;
          var run = c - start;
          var rect = rectTopDown(layer, xMm + start * mod, yMm + r * mod, run * mod + 0.02, mod + 0.02, pageHMm);
          rect.stroked = false;
          rect.filled = true;
          rect.fillColor = col;
        } else {
          c++;
        }
      }
    }
  }

  function drawEAN13(layer, bits, digits, xMm, yMm, wMm, hMm, pageHMm, col, fontMono) {
    var barW = wMm / bits.length;
    var i = 0;
    while (i < bits.length) {
      if (bits.charAt(i) === "1") {
        var s = i;
        while (i < bits.length && bits.charAt(i) === "1") i++;
        var isGuard = (s < 3) || (s >= 45 && s < 50) || (s >= 92);
        var bh = isGuard ? hMm : (hMm - 3.2);
        var rect = rectTopDown(layer, xMm + s * barW, yMm, (i - s) * barW, bh, pageHMm);
        rect.stroked = false;
        rect.filled = true;
        rect.fillColor = col;
      } else {
        i++;
      }
    }
    var spaced = digits.charAt(0) + "  " + digits.substr(1, 6) + "  " + digits.substr(7, 6);
    addText(layer, spaced, xMm + wMm * 0.5, yMm + hMm - 2.6, 6.8, fontMono, col, pageHMm, "center", 60);
  }

  function drawPanelBackgrounds(lyrBG, lyrVec, lyrFinish, cfg, fx, bx, py, pw, ph, pageHMm, colCream, colSlate, colTerra, colBrass, colInk, colMuted, colCreamLine) {
    var b = cfg.bleed_mm;
    // Bleed fills
    var fBleed = rectTopDown(lyrBG, fx - b, py - b, pw + 2 * b, ph + 2 * b, pageHMm);
    fBleed.stroked = false; fBleed.filled = true; fBleed.fillColor = colCream;

    var bBleed = rectTopDown(lyrBG, bx - b, py - b, pw + 2 * b, ph + 2 * b, pageHMm);
    bBleed.stroked = false; bBleed.filled = true; bBleed.fillColor = colCream;

    // Front lower monsoon slate architectural color-block (top 142mm cream, bottom 88mm slate)
    var splitY = py + 142;
    var fLow = rectTopDown(lyrBG, fx - b, splitY, pw + 2 * b, ph - 142 + b, pageHMm);
    fLow.stroked = false; fLow.filled = true; fLow.fillColor = colSlate;

    // Subtle rain-contour topographic arcs CLIPPED strictly inside front cream zone
    var arcClipGroup = lyrVec.groupItems.add();
    arcClipGroup.name = "RainContoursClipped";
    var arcMask = rectTopDown(arcClipGroup, fx - b, py - b, pw + 2 * b, 142 + b, pageHMm);
    arcMask.stroked = false; arcMask.filled = false;
    for (var ri = 0; ri < 7; ri++) {
      var rx = 24 + ri * 12;
      var ry = 16 + ri * 8.5;
      var arc = drawArcWave(arcClipGroup, fx + pw * 0.5, splitY + 4, rx, ry, 180, 360, 44, pageHMm, colBrass, ri % 2 === 0 ? 0.55 : 0.3);
      arc.move(arcClipGroup, ElementPlacement.PLACEATEND);
    }
    arcMask.move(arcClipGroup, ElementPlacement.PLACEATBEGINNING);
    arcClipGroup.clipped = true;
    arcMask.clipping = true;

    // Thin horizontal brass band separating cream and slate zones
    var rule = rectTopDown(lyrFinish, fx - b, splitY - 1.2, pw + 2 * b, 2.4, pageHMm);
    rule.stroked = false; rule.filled = true; rule.fillColor = colBrass;

    // Minimalist coffee-leaf + river-wave monogram crest (native Bezier/polygon)
    var mcx = fx + pw * 0.5;
    var mcy = py + 31;
    var outerRing = ellipseTopDown(lyrFinish, mcx, mcy, 7.8, 7.8, pageHMm);
    outerRing.filled = false; outerRing.stroked = true; outerRing.strokeColor = colTerra; outerRing.strokeWidth = 0.85;
    // Two raindrop-leaf petals
    var petalL = ellipseTopDown(lyrVec, mcx - 2.3, mcy - 0.5, 2.4, 4.1, pageHMm);
    petalL.filled = true; petalL.fillColor = colSlate; petalL.stroked = false;
    var petalR = ellipseTopDown(lyrVec, mcx + 2.3, mcy + 0.5, 2.4, 4.1, pageHMm);
    petalR.filled = true; petalR.fillColor = colTerra; petalR.stroked = false;
    // Center S-wave cut representing Kaveri river
    drawArcWave(lyrVec, mcx, mcy, 4.0, 1.5, 190, 350, 18, pageHMm, colCream, 0.9);

    // Front top hairline framing rule (below zipper strip)
    lineTopDown(lyrVec, fx + 12, py + 43, fx + pw - 12, py + 43, pageHMm).strokeColor = colBrass;
    lyrVec.pathItems[0].strokeWidth = 0.5;

    // Clean divider dot accents between ORIGIN / ALTITUDE / ROAST columns (zero label collision)
    var noteY = splitY + 46;
    var sepXs = [fx + 52, fx + 98];
    for (var ni = 0; ni < sepXs.length; ni++) {
      var dot = ellipseTopDown(lyrFinish, sepXs[ni], noteY, 1.0, 1.0, pageHMm);
      dot.filled = true; dot.fillColor = colTerra; dot.stroked = false;
    }

    // Bottom subtle batch stripe inside slate band
    var tagLine = lineTopDown(lyrVec, fx + 14, py + ph - 18, fx + pw - 14, py + ph - 18, pageHMm);
    tagLine.strokeColor = colCreamLine; tagLine.strokeWidth = 0.4;

    // Back panel header slate band (top 36mm) + subtle top brass rule
    var bHdr = rectTopDown(lyrBG, bx - b, py - b, pw + 2 * b, 40 + b, pageHMm);
    bHdr.stroked = false; bHdr.filled = true; bHdr.fillColor = colSlate;
    var bRule = rectTopDown(lyrFinish, bx - b, py + 40, pw + 2 * b, 1.8, pageHMm);
    bRule.stroked = false; bRule.filled = true; bRule.fillColor = colBrass;

    // Back section dividers (ample breathing room below estate story)
    var divYs = [py + 92, py + 127, py + 162];
    for (var di = 0; di < divYs.length; di++) {
      var dl = lineTopDown(lyrVec, bx + 12, divYs[di], bx + pw - 12, divYs[di], pageHMm);
      dl.strokeColor = colBrass; dl.strokeWidth = 0.45;
    }

    // Roast profile meter (3 dots out of 5 active = Medium-Dark)
    var barX = bx + 100;
    var barY = py + 105;
    for (var bi = 0; bi < 5; bi++) {
      var pip = ellipseTopDown(lyrVec, barX + bi * 6.8, barY, 2.2, 2.2, pageHMm);
      if (bi < 3) {
        pip.filled = true; pip.fillColor = colTerra; pip.stroked = false;
      } else {
        pip.filled = false; pip.stroked = true; pip.strokeColor = colSlate; pip.strokeWidth = 0.55;
      }
    }

    // Clean matte white barcode/QR zone (guaranteed scanner contrast)
    var scanBox = roundRectTopDown(lyrBG, bx + 12, py + 169, pw - 24, 46, 2.5, pageHMm);
    scanBox.filled = true; scanBox.fillColor = hexToRGB("#FFFFFF");
    scanBox.stroked = true; scanBox.strokeColor = colBrass; scanBox.strokeWidth = 0.4;

    // Green FSSAI Veg mark (standard square + centered circle)
    var vx = bx + pw - 20;
    var vy = py + 132;
    var vegCol = hexToRGB("#1F6B3B");
    var vegSq = rectTopDown(lyrVec, vx, vy, 7.2, 7.2, pageHMm);
    vegSq.filled = false; vegSq.stroked = true; vegSq.strokeColor = vegCol; vegSq.strokeWidth = 0.85;
    var vegDot = ellipseTopDown(lyrVec, vx + 3.6, vy + 3.6, 2.0, 2.0, pageHMm);
    vegDot.filled = true; vegDot.fillColor = vegCol; vegDot.stroked = false;

    // Degassing valve graphic on back upper-center (flat graphic indicator)
    var valveX = bx + pw * 0.5;
    var valveY = py + 58;
    var vOuter = ellipseTopDown(lyrVec, valveX, valveY, 6.2, 6.2, pageHMm);
    vOuter.filled = false; vOuter.stroked = true; vOuter.strokeColor = colBrass; vOuter.strokeWidth = 0.5;
    for (var vi = 0; vi < 6; vi++) {
      var ang = vi * 60 * Math.PI / 180.0;
      var vh = ellipseTopDown(lyrVec, valveX + Math.cos(ang) * 2.5, valveY + Math.sin(ang) * 2.5, 0.65, 0.65, pageHMm);
      vh.filled = true; vh.fillColor = colBrass; vh.stroked = false;
    }
  }

  function populateTypography(lyrType, cfg, fx, bx, py, pw, ph, pageHMm, colCream, colSlate, colTerra, colBrass, colInk, colMuted, fontDisp, fontDispIt, fontSans, fontSansBold, fontMono) {
    // --- FRONT PANEL ---
    addText(lyrType, cfg.brand_kicker, fx + pw * 0.5, py + 47, 7.5, fontMono, colSlate, pageHMm, "center", 180);
    addText(lyrType, cfg.brand_display, fx + pw * 0.5, py + 59, 17, fontDisp, colSlate, pageHMm, "center", 120);

    addText(lyrType, cfg.product_line_1, fx + pw * 0.5, py + 79, 27, fontDisp, colSlate, pageHMm, "center", 10, 28);
    addText(lyrType, cfg.product_line_2, fx + pw * 0.5, py + 92, 27, fontDisp, colTerra, pageHMm, "center", 10, 28);

    addText(lyrType, cfg.product_subtitle, fx + pw * 0.5, py + 111, 8.2, fontMono, colInk, pageHMm, "center", 160);
    addText(lyrType, cfg.tagline, fx + pw * 0.5, py + 123, 12.5, fontDispIt, colSlate, pageHMm, "center", 20);

    // Lower slate panel hero copy
    addText(lyrType, "TASTING NOTES", fx + pw * 0.5, py + 157, 6.8, fontMono, colBrass, pageHMm, "center", 210);
    addText(lyrType, cfg.tasting_notes_line, fx + pw * 0.5, py + 168, 12.0, fontDisp, colCream, pageHMm, "center", 30);

    addText(lyrType, "ORIGIN", fx + 24, py + 184, 5.8, fontMono, colBrass, pageHMm, "left", 160);
    addText(lyrType, "Chikmagalur, IN", fx + 24, py + 190, 7.8, fontSansBold, colCream, pageHMm, "left", 10);

    addText(lyrType, "ALTITUDE", fx + 75, py + 184, 5.8, fontMono, colBrass, pageHMm, "center", 160);
    addText(lyrType, "1,350 m ASL", fx + 75, py + 190, 7.8, fontSansBold, colCream, pageHMm, "center", 10);

    addText(lyrType, "ROAST", fx + 126, py + 184, 5.8, fontMono, colBrass, pageHMm, "right", 160);
    addText(lyrType, "Medium-Dark", fx + 126, py + 190, 7.8, fontSansBold, colCream, pageHMm, "right", 10);

    addText(lyrType, "NET WT: " + cfg.net_weight, fx + 14, py + ph - 14, 7.6, fontSansBold, colCream, pageHMm, "left", 40);
    addText(lyrType, "100% ARABICA  •  WHOLE BEAN", fx + pw - 14, py + ph - 14, 6.2, fontMono, colBrass, pageHMm, "right", 90);

    // --- BACK PANEL ---
    addText(lyrType, "ESTATE STORY", bx + 12, py + 18, 6.6, fontMono, colBrass, pageHMm, "left", 200);
    addText(lyrType, cfg.back_headline, bx + 12, py + 26, 13.5, fontDisp, colCream, pageHMm, "left", 15);
    addText(lyrType, cfg.batch_label, bx + pw - 12, py + 26, 6.5, fontMono, colBrass, pageHMm, "right", 100);

    addText(lyrType, cfg.back_story, bx + 12, py + 67, 7.2, fontSans, colInk, pageHMm, "left", 0, 10.2);

    // Brew / Roast row
    addText(lyrType, "BREW GUIDE", bx + 12, py + 97, 6.4, fontMono, colTerra, pageHMm, "left", 180);
    addText(lyrType, "Pour-Over (V60)  •  Moka Pot  •  French Press", bx + 12, py + 105, 7.8, fontSansBold, colSlate, pageHMm, "left", 0);
    addText(lyrType, "Ratio 1:15  •  92–94 °C  •  Medium-Coarse Grind", bx + 12, py + 112, 6.9, fontSans, colMuted, pageHMm, "left", 0);
    addText(lyrType, "ROAST LEVEL", bx + 100, py + 97, 6.0, fontMono, colTerra, pageHMm, "left", 160);
    addText(lyrType, "Medium-Dark (3/5)", bx + 100, py + 112, 6.4, fontSans, colMuted, pageHMm, "left", 0);

    // Ingredients & Storage
    addText(lyrType, "INGREDIENTS & STORAGE", bx + 12, py + 131, 6.4, fontMono, colTerra, pageHMm, "left", 180);
    addText(lyrType, "100% Roasted Arabica Whole Coffee Beans. Single origin.", bx + 12, py + 139, 7.2, fontSansBold, colInk, pageHMm, "left", 0);
    addText(lyrType, "Store in a cool, dry place away from direct sunlight. Reseal zipper\nafter every pour. Best brewed within 45 days of roast date.", bx + 12, py + 146, 6.6, fontSans, colMuted, pageHMm, "left", 0, 9.2);
    addText(lyrType, "VEG", bx + pw - 16.4, py + 142, 5.2, fontMono, hexToRGB("#1F6B3B"), pageHMm, "center", 80);

    // Legal Metrology (India baseline incl. MRP, Unit Sale Price, Country of Origin)
    addText(lyrType, "MRP (Incl. of all taxes): " + cfg.mrp_display, bx + 12, py + 174, 8.8, fontSansBold, colSlate, pageHMm, "left", 0);
    addText(lyrType, "Unit Sale Price: " + cfg.unit_sale_price + "   |   Net Wt: " + cfg.net_weight, bx + 12, py + 182, 7.1, fontSansBold, colTerra, pageHMm, "left", 0);
    addText(lyrType, "Country of Origin: " + cfg.country_of_origin + "   |   FSSAI Lic: " + cfg.fssai_lic, bx + 12, py + 189, 6.4, fontSans, colInk, pageHMm, "left", 0);
    addText(lyrType, "Roasted & Packed by: " + cfg.manufacturer, bx + 12, py + 196, 5.9, fontSans, colMuted, pageHMm, "left", 0);
    addText(lyrType, "Mfg: " + cfg.mfg_date + "   |   Best Before: 9 months from Mfg", bx + 12, py + 202.5, 5.9, fontMono, colInk, pageHMm, "left", 0);
    addText(lyrType, "Batch: " + cfg.batch_no + "   |   " + cfg.consumer_care, bx + 12, py + 208.5, 5.6, fontSans, colMuted, pageHMm, "left", 0);

    addText(lyrType, "SCAN TO BREW", bx + 118.5, py + 191.5, 4.7, fontMono, colSlate, pageHMm, "center", 110);
  }

  function main() {
    var oldUI = app.userInteractionLevel;
    app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;

    var cfgPath = $.getenv("ADS_POUCH_CONFIG");
    if (!cfgPath) {
      cfgPath = File($.fileName).parent.fsName + "/pouch_spec.json";
    }
    var cfg = parseJSON(readTextFile(cfgPath));

    var pw = cfg.panel_width_mm;   // e.g. 150
    var ph = cfg.panel_height_mm;  // e.g. 230
    var b = cfg.bleed_mm;          // e.g. 3
    var gap = 22;
    var marginX = 24;
    var marginTop = 28;
    var marginBot = 26;

    var pageWMm = marginX * 2 + pw * 2 + gap;
    var pageHMm = marginTop + ph + marginBot;
    var fx = marginX;
    var bx = marginX + pw + gap;
    var py = marginTop;

    var doc = app.documents.add(DocumentColorSpace.CMYK, pageWMm * MM, pageHMm * MM);
    doc.rulerOrigin = [0, 0];

    // Rename base layer & create exact Art Director Studio stack (bottom -> top)
    var lyrBG = doc.layers[0];
    lyrBG.name = "00 SUBSTRATE BACKGROUND";
    var lyrArt = doc.layers.add(); lyrArt.name = "01 PRODUCT ARTWORK";
    var lyrVec = doc.layers.add(); lyrVec.name = "02 VECTOR GRAPHICS ICONS";
    var lyrType = doc.layers.add(); lyrType.name = "03 LIVE TYPOGRAPHY";
    var lyrSpot = doc.layers.add(); lyrSpot.name = "04 SPOT BRAND UNDERBASE";
    var lyrFinish = doc.layers.add(); lyrFinish.name = "05 FINISH PLATES";
    var lyrFold = doc.layers.add(); lyrFold.name = "06 DIELINE FOLD SEAL";
    var lyrCut = doc.layers.add(); lyrCut.name = "07 DIELINE CUT";

    // Colors (CMYK + dedicated Spot swatches)
    var colCream = makeCMYK(4, 5, 11, 0);
    var colCreamLine = makeCMYK(4, 5, 11, 15);
    var colSlate = makeSpot(doc, "KAVERI_MONSOON_SLATE", 86, 52, 54, 48, 100);
    var colTerra = makeSpot(doc, "KAVERI_HARVEST_TERRA", 18, 68, 82, 8, 100);
    var colBrass = makeSpot(doc, "KAVERI_BRASS_FOIL", 16, 36, 68, 10, 100);
    var colInk = makeCMYK(72, 60, 62, 72);
    var colMuted = makeCMYK(42, 36, 44, 24);
    var colCut = makeSpot(doc, "DIELINE_CUT", 0, 100, 0, 0, 100);
    var colFold = makeSpot(doc, "DIELINE_FOLD", 100, 0, 0, 0, 100);
    var colWhite = makeCMYK(0, 0, 0, 0);
    var colBlack = makeCMYK(0, 0, 0, 100);

    // Sheet backdrop (clean studio presentation frame)
    var sheetBg = rectTopDown(lyrBG, 0, 0, pageWMm, pageHMm, pageHMm);
    sheetBg.stroked = false; sheetBg.filled = true; sheetBg.fillColor = makeCMYK(3, 3, 5, 2);

    // Verified installed fonts (Roboto carries crisp ₹ rupee glyph across Windows/Adobe)
    var fontDisp = findFont(["PlayfairDisplay-SemiBold", "PlayfairDisplay-Medium", "Georgia-Bold", "TimesNewRomanPS-BoldMT"]);
    var fontDispIt = findFont(["Georgia-Italic", "TimesNewRomanPS-ItalicMT", "PlayfairDisplay-SemiBold"]);
    var fontSans = findFont(["Roboto-Regular", "Inter-Regular", "ArialMT"]);
    var fontSansBold = findFont(["Roboto-Bold", "Inter-Bold", "Arial-BoldMT"]);
    var fontMono = findFont(["Consolas", "CourierNewPSMT", "Roboto-Medium"]);

    // Sheet header/footer technical legend on live typography layer
    addText(lyrType, cfg.sheet_title, marginX, 11, 10.5, fontSansBold, colInk, pageHMm, "left", 30);
    addText(lyrType, "SCALE 1:1 mm   •   BLEED " + b + " mm   •   SUBSTRATE: MATTE UNBLEACHED COTTON-LAMINATE", pageWMm - marginX, 11, 6.8, fontMono, colMuted, pageHMm, "right", 60);
    addText(lyrType, "FRONT PANEL (" + pw + " × " + ph + " mm)", fx + pw * 0.5, py + ph + 7.5, 6.6, fontMono, colSlate, pageHMm, "center", 120);
    addText(lyrType, "BACK PANEL (" + pw + " × " + ph + " mm)", bx + pw * 0.5, py + ph + 7.5, 6.6, fontMono, colSlate, pageHMm, "center", 120);
    addText(lyrType, "MAGENTA = CUT / TEAR NOTCH   •   CYAN DASHED = HEAT SEAL / ZIPPER / GUSSET FOLD   •   SPOTS: SLATE / TERRA / BRASS", pageWMm - marginX, pageHMm - 8.5, 5.5, fontMono, colMuted, pageHMm, "right", 40);

    // Draw swatch chips cleanly at bottom-left, clear of panel labels
    var swX = marginX;
    var swY = pageHMm - 11.5;
    var swCols = [
      { n: "SLATE", c: colSlate },
      { n: "TERRA", c: colTerra },
      { n: "BRASS", c: colBrass }
    ];
    for (var si = 0; si < swCols.length; si++) {
      var chip = rectTopDown(lyrSpot, swX + si * 28, swY, 5, 3.8, pageHMm);
      chip.stroked = true; chip.strokeColor = colInk; chip.strokeWidth = 0.25; chip.filled = true; chip.fillColor = swCols[si].c;
      addText(lyrType, swCols[si].n, swX + si * 28 + 6.5, swY + 3.0, 5.1, fontMono, colInk, pageHMm, "left", 80);
    }

    // Core artwork & typography
    drawPanelBackgrounds(lyrBG, lyrVec, lyrFinish, cfg, fx, bx, py, pw, ph, pageHMm, colCream, colSlate, colTerra, colBrass, colInk, colMuted, colCreamLine);
    populateTypography(lyrType, cfg, fx, bx, py, pw, ph, pageHMm, colCream, colSlate, colTerra, colBrass, colInk, colMuted, fontDisp, fontDispIt, fontSans, fontSansBold, fontMono);

    // Native vector QR code & EAN-13 barcode on matte white zone (zero overlap)
    drawQR(lyrVec, cfg.qr_matrix, bx + 109.5, py + 172, 18, pageHMm, colInk);
    drawEAN13(lyrVec, cfg.ean13_bits, cfg.ean13_digits, bx + 102, py + 198.5, 33, 12.0, pageHMm, colInk, fontMono);

    // Invisible anchor marker inside 01 PRODUCT ARTWORK for optional placed photo overlay
    var artNote = addText(lyrArt, " ", fx + 2, py + 2, 1, fontSans, colWhite, pageHMm, "left", 0);
    artNote.opacity = 0;

    // --- 06 DIELINE FOLD / SEAL (dashed cyan, overprint) ---
    var panelXs = [fx, bx];
    for (var pi = 0; pi < panelXs.length; pi++) {
      var px = panelXs[pi];
      // 10mm side & top heat-seal lines
      var inner = rectTopDown(lyrFold, px + 10, py + 10, pw - 20, ph - 10, pageHMm);
      inner.filled = false; inner.stroked = true; inner.strokeColor = colFold;
      inner.strokeWidth = 0.45; inner.strokeDashes = [3, 2]; inner.strokeOverprint = true;
      // Zipper channel (34mm–40mm from top)
      var z1 = lineTopDown(lyrFold, px + 10, py + 34, px + pw - 10, py + 34, pageHMm);
      z1.strokeColor = colFold; z1.strokeWidth = 0.4; z1.strokeDashes = [2, 1.5]; z1.strokeOverprint = true;
      var z2 = lineTopDown(lyrFold, px + 10, py + 40, px + pw - 10, py + 40, pageHMm);
      z2.strokeColor = colFold; z2.strokeWidth = 0.4; z2.strokeDashes = [2, 1.5]; z2.strokeOverprint = true;
      // Bottom gusset fold hint
      var gf = lineTopDown(lyrFold, px + 10, py + ph - 40, px + pw - 10, py + ph - 40, pageHMm);
      gf.strokeColor = colFold; gf.strokeWidth = 0.35; gf.strokeDashes = [4, 2.5]; gf.strokeOverprint = true;
    }

    // --- 07 DIELINE CUT (magenta hairline + tear notches, overprint) ---
    for (var ci = 0; ci < panelXs.length; ci++) {
      var cxp = panelXs[ci];
      var cutRect = roundRectTopDown(lyrCut, cxp, py, pw, ph, 5, pageHMm);
      cutRect.filled = false; cutRect.stroked = true; cutRect.strokeColor = colCut;
      cutRect.strokeWidth = 0.65; cutRect.strokeOverprint = true;
      // Tear notches at y = 26 mm from top
      drawPolygon(lyrCut, [[cxp, py + 24.5], [cxp + 4.2, py + 26], [cxp, py + 27.5]], pageHMm, null, colCut, 0.55, false).strokeOverprint = true;
      drawPolygon(lyrCut, [[cxp + pw, py + 24.5], [cxp + pw - 4.2, py + 26], [cxp + pw, py + 27.5]], pageHMm, null, colCut, 0.55, false).strokeOverprint = true;
    }

    // Lock technical dieline & finish plates
    lyrCut.locked = true;
    lyrFold.locked = true;
    lyrFinish.locked = true;

    // 1. Save editable .ai master
    var aiFile = new File(cfg.out_ai);
    var aiOpts = new IllustratorSaveOptions();
    aiOpts.pdfCompatible = true;
    aiOpts.embedICCProfile = true;
    aiOpts.compressed = true;
    doc.saveAs(aiFile, aiOpts);

    // 2. Save Press-Ready .pdf with embedded fonts
    var pdfFile = new File(cfg.out_pdf);
    var pdfOpts = new PDFSaveOptions();
    pdfOpts.compatibility = PDFCompatibility.ACROBAT6;
    pdfOpts.preserveEditability = false;
    pdfOpts.embedAllFonts = true;
    pdfOpts.fontSubsetThreshold = 100;
    pdfOpts.compressArt = true;
    pdfOpts.generateThumbnails = false;
    doc.saveAs(pdfFile, pdfOpts);

    // 3. Export presentation dieline sheet PNG (2200 px wide)
    var pngOpts = new ExportOptionsPNG24();
    pngOpts.antiAliasing = true;
    pngOpts.artBoardClipping = true;
    pngOpts.transparency = false;
    var scaleSheet = (2200.0 / (pageWMm * MM)) * 100.0;
    pngOpts.horizontalScale = scaleSheet;
    pngOpts.verticalScale = scaleSheet;
    doc.exportFile(new File(cfg.out_sheet_png), ExportType.PNG24, pngOpts);

    // 4. Export clean dieline-free UV front & back panel PNGs for Blender 3D pouch
    unlockAll(doc);
    lyrCut.visible = false;
    lyrFold.visible = false;
    var abScale = (1200.0 / (pw * MM)) * 100.0;
    var uvOpts = new ExportOptionsPNG24();
    uvOpts.antiAliasing = true;
    uvOpts.artBoardClipping = true;
    uvOpts.transparency = false;
    uvOpts.horizontalScale = abScale;
    uvOpts.verticalScale = abScale;

    // Front UV crop (artboardRect uses Illustrator [left, top, right, bottom])
    doc.artboards[0].artboardRect = [fx * MM, (pageHMm - py) * MM, (fx + pw) * MM, (pageHMm - (py + ph)) * MM];
    doc.exportFile(new File(cfg.out_uv_front), ExportType.PNG24, uvOpts);

    // Back UV crop
    doc.artboards[0].artboardRect = [bx * MM, (pageHMm - py) * MM, (bx + pw) * MM, (pageHMm - (py + ph)) * MM];
    doc.exportFile(new File(cfg.out_uv_back), ExportType.PNG24, uvOpts);

    // Restore full sheet artboard and close without overwriting saved .ai/.pdf
    doc.close(SaveOptions.DONOTSAVECHANGES);
    app.userInteractionLevel = oldUI;
  }

  main();
})();
