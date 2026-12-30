/*
  multi_artboard_campaign.jsx — Direct Multi-Artboard Photoshop Builder
  Part of Art Director Studio (skills/ad-campaign/scripts/)

  Reads JSON config from $.getenv("ADS_CAMPAIGN_CONFIG") and assembles a genuine
  multi-artboard editable .psd directly inside masterDoc (zero LayerSet.move INSIDE
  calls — avoids ExtendScript Error 1220) with:
    - Editable SolidFill BG layers
    - Embedded Smart Object packshot + separate soft Shadow layer
    - Live editable TextLayers kept at default text-content names (ZERO underscores)
    - Simple plain-English groups ("Copy", "Callouts")

  ExtendScript ES3-compatible.
*/

(function () {
  var c2t = function (s) { return app.charIDToTypeID(s); };
  var s2t = function (s) { return app.stringIDToTypeID(s); };

  function parseJSON(str) {
    return eval("(" + str + ")");
  }

  function readTextFile(path) {
    var f = new File(path);
    if (!f.exists) throw new Error("Config file not found: " + path);
    f.encoding = "UTF-8";
    f.open("r");
    var txt = f.read();
    f.close();
    return txt;
  }

  function hexToRGB(hex) {
    var h = hex.replace("#", "");
    return [
      parseInt(h.substr(0, 2), 16),
      parseInt(h.substr(2, 2), 16),
      parseInt(h.substr(4, 2), 16)
    ];
  }

  function makeSolidColorLayer(name, hex, x, y, w, h, opacityVal) {
    var rgb = hexToRGB(hex);
    var desc = new ActionDescriptor();
    var ref = new ActionReference();
    ref.putClass(s2t("contentLayer"));
    desc.putReference(c2t("null"), ref);

    var layerDesc = new ActionDescriptor();
    var colorDesc = new ActionDescriptor();
    var rgbDesc = new ActionDescriptor();
    rgbDesc.putDouble(c2t("Rd  "), rgb[0]);
    rgbDesc.putDouble(c2t("Grn "), rgb[1]);
    rgbDesc.putDouble(c2t("Bl  "), rgb[2]);
    colorDesc.putObject(c2t("Clr "), c2t("RGBC"), rgbDesc);
    layerDesc.putObject(c2t("Type"), s2t("solidColorLayer"), colorDesc);
    layerDesc.putString(c2t("Nm  "), name);

    if (w !== undefined && h !== undefined) {
      var shapeDesc = new ActionDescriptor();
      shapeDesc.putUnitDouble(c2t("Top "), c2t("#Pxl"), y);
      shapeDesc.putUnitDouble(c2t("Left"), c2t("#Pxl"), x);
      shapeDesc.putUnitDouble(c2t("Btom"), c2t("#Pxl"), y + h);
      shapeDesc.putUnitDouble(c2t("Rght"), c2t("#Pxl"), x + w);
      layerDesc.putObject(c2t("Shp "), c2t("Rctn"), shapeDesc);
    }

    desc.putObject(c2t("Usng"), s2t("contentLayer"), layerDesc);
    executeAction(c2t("Mk  "), desc, DialogModes.NO);

    var lyr = app.activeDocument.activeLayer;
    lyr.name = name;
    if (opacityVal !== undefined) lyr.opacity = opacityVal;
    return lyr;
  }

  function makeEllipseShadow(name, cx, cy, rx, ry, hex, opacityVal) {
    var desc = new ActionDescriptor();
    var ref = new ActionReference();
    ref.putClass(s2t("contentLayer"));
    desc.putReference(c2t("null"), ref);
    var rgb = hexToRGB(hex);
    var layerDesc = new ActionDescriptor();
    var colorDesc = new ActionDescriptor();
    var rgbDesc = new ActionDescriptor();
    rgbDesc.putDouble(c2t("Rd  "), rgb[0]);
    rgbDesc.putDouble(c2t("Grn "), rgb[1]);
    rgbDesc.putDouble(c2t("Bl  "), rgb[2]);
    colorDesc.putObject(c2t("Clr "), c2t("RGBC"), rgbDesc);
    layerDesc.putObject(c2t("Type"), s2t("solidColorLayer"), colorDesc);
    layerDesc.putString(c2t("Nm  "), name);
    var shapeDesc = new ActionDescriptor();
    shapeDesc.putUnitDouble(c2t("Top "), c2t("#Pxl"), cy - ry);
    shapeDesc.putUnitDouble(c2t("Left"), c2t("#Pxl"), cx - rx);
    shapeDesc.putUnitDouble(c2t("Btom"), c2t("#Pxl"), cy + ry);
    shapeDesc.putUnitDouble(c2t("Rght"), c2t("#Pxl"), cx + rx);
    layerDesc.putObject(c2t("Shp "), c2t("Elps"), shapeDesc);
    desc.putObject(c2t("Usng"), s2t("contentLayer"), layerDesc);
    executeAction(c2t("Mk  "), desc, DialogModes.NO);
    var lyr = app.activeDocument.activeLayer;
    lyr.name = name;
    lyr.opacity = opacityVal;
    return lyr;
  }

  function placeSmartObject(filePath, targetName, cx, cy, maxW, maxH) {
    var f = new File(filePath);
    if (!f.exists) throw new Error("Image not found: " + filePath);
    var desc = new ActionDescriptor();
    desc.putPath(c2t("null"), f);
    desc.putEnumerated(c2t("FTcs"), c2t("QCSt"), c2t("Qcsa"));
    executeAction(c2t("Plc "), desc, DialogModes.NO);

    var lyr = app.activeDocument.activeLayer;
    lyr.name = targetName;
    var b = lyr.bounds;
    var bw = b[2].as("px") - b[0].as("px");
    var bh = b[3].as("px") - b[1].as("px");
    if (maxW && maxH && bw > 0 && bh > 0) {
      var scale = Math.min(maxW / bw, maxH / bh) * 100.0;
      lyr.resize(scale, scale, AnchorPosition.MIDDLECENTER);
    }
    b = lyr.bounds;
    var curCx = (b[0].as("px") + b[2].as("px")) * 0.5;
    var curCy = (b[1].as("px") + b[3].as("px")) * 0.5;
    lyr.translate(cx - curCx, cy - curCy);
    return lyr;
  }

  function addTextLayer(container, text, x, y, sizePx, hex, fontCandidates, align, trackingVal, leadingPx) {
    var lyr = container.artLayers.add();
    lyr.kind = LayerKind.TEXT;
    var ti = lyr.textItem;
    // Photoshop ExtendScript requires CR (\r) for line breaks — LF (\n) renders as a missing-glyph box!
    ti.contents = text.replace(/\r\n|\n/g, "\r");
    ti.position = [new UnitValue(x, "px"), new UnitValue(y, "px")];
    ti.size = new UnitValue(sizePx, "px");

    var col = new SolidColor();
    var rgb = hexToRGB(hex);
    col.rgb.red = rgb[0];
    col.rgb.green = rgb[1];
    col.rgb.blue = rgb[2];
    ti.color = col;

    for (var i = 0; i < fontCandidates.length; i++) {
      try {
        ti.font = fontCandidates[i];
        break;
      } catch (e) {}
    }

    if (trackingVal !== undefined && trackingVal !== null) {
      ti.tracking = trackingVal;
    }
    if (leadingPx !== undefined && leadingPx !== null) {
      ti.useAutoLeading = false;
      ti.leading = new UnitValue(leadingPx, "px");
    }
    if (align === "center") {
      ti.justification = Justification.CENTER;
    } else if (align === "right") {
      ti.justification = Justification.RIGHT;
    } else {
      ti.justification = Justification.LEFT;
    }

    // Natural default Photoshop naming: actual text content, single-spaced, no underscores
    var cleanName = text.replace(/\r|\n/g, " ").replace(/_/g, " ").replace(/\s+/g, " ");
    if (cleanName.length > 44) cleanName = cleanName.substr(0, 44);
    lyr.name = cleanName;
    return lyr;
  }

  function createArtboard(name, left, top, width, height) {
    var desc = new ActionDescriptor();
    var ref = new ActionReference();
    ref.putClass(s2t("layerSection"));
    desc.putReference(c2t("null"), ref);

    var abDesc = new ActionDescriptor();
    abDesc.putString(c2t("Nm  "), name);
    abDesc.putBoolean(s2t("artboardEnabled"), true);

    var abRect = new ActionDescriptor();
    var rect = new ActionDescriptor();
    rect.putDouble(c2t("Top "), top);
    rect.putDouble(c2t("Left"), left);
    rect.putDouble(c2t("Btom"), top + height);
    rect.putDouble(c2t("Rght"), left + width);
    abRect.putObject(s2t("artboardRect"), s2t("classFloatRect"), rect);
    abDesc.putObject(s2t("artboard"), s2t("artboard"), abRect);

    desc.putObject(c2t("Usng"), s2t("layerSection"), abDesc);
    executeAction(c2t("Mk  "), desc, DialogModes.NO);
    return app.activeDocument.activeLayer;
  }

  function safeRemove(doc, lyr) {
    doc.activeLayer = lyr;
    lyr.remove();
  }

  function main() {
    var oldDialogs = app.displayDialogs;
    var oldUnits = app.preferences.rulerUnits;
    app.displayDialogs = DialogModes.NO;
    app.preferences.rulerUnits = Units.PIXELS;

    var cfgPath = $.getenv("ADS_CAMPAIGN_CONFIG");
    if (!cfgPath) cfgPath = File($.fileName).parent.fsName + "/campaign_spec.json";
    var cfg = parseJSON(readTextFile(cfgPath));

    var w = cfg.artboard_w;
    var h = cfg.artboard_h;
    var gap = cfg.artboard_gap || 100;
    var count = cfg.artboards.length;
    var masterW = count * w + (count - 1) * gap;
    var masterH = h;

    var dispFonts = ["PlayfairDisplay-SemiBold", "Georgia-Bold", "TimesNewRomanPS-BoldMT"];
    var dispItFonts = ["Georgia-Italic", "TimesNewRomanPS-ItalicMT"];
    var sansFonts = ["Roboto-Regular", "Inter-Regular", "ArialMT"];
    var sansBold = ["Roboto-Bold", "Inter-Bold", "Arial-BoldMT"];
    var monoFonts = ["Consolas", "Roboto-Medium", "CourierNewPSMT"];

    var masterDoc = app.documents.add(masterW, masterH, 72, "Campaign Master", NewDocumentMode.RGB, DocumentFill.TRANSPARENT);
    var rootSentinel = masterDoc.artLayers[0];

    for (var i = 0; i < count; i++) {
      var abSpec = cfg.artboards[i];
      var offsetX = i * (w + gap);

      // Build genuine Artboard directly inside masterDoc (zero moves, zero anchors)
      masterDoc.activeLayer = rootSentinel;
      var ab = createArtboard(abSpec.name, offsetX, 0, w, h);
      masterDoc.activeLayer = ab;

      // Each new layer stacks automatically ON TOP of the previous active layer inside ab
      makeSolidColorLayer("BG", abSpec.bg_hex, offsetX, 0, w, h, 100);

      if (abSpec.band_hex) {
        makeSolidColorLayer("Accent band", abSpec.band_hex, offsetX, abSpec.band_y, w, h - abSpec.band_y, 100);
        makeSolidColorLayer("Brass rule", "#C99A5B", offsetX, abSpec.band_y - 3, w, 6, 100);
      }

      makeEllipseShadow("Shadow", offsetX + abSpec.pack_cx, abSpec.shadow_cy, abSpec.shadow_rx, abSpec.shadow_ry, "#0E1614", abSpec.shadow_opacity);
      placeSmartObject(cfg.packshot_png, "Product", offsetX + abSpec.pack_cx, abSpec.pack_cy, abSpec.pack_max_w, abSpec.pack_max_h);

      // Plain-English Callouts group (created directly inside ab above Product)
      if (abSpec.callouts && abSpec.callouts.length > 0) {
        var cGroup = ab.layerSets.add();
        cGroup.name = "Callouts";
        masterDoc.activeLayer = cGroup;

        for (var ci = 0; ci < abSpec.callouts.length; ci++) {
          var c = abSpec.callouts[ci];
          var cx0 = offsetX + c.x;
          makeSolidColorLayer("Card " + (ci + 1), c.card_hex, cx0, c.y, c.w, c.h, c.opacity || 96);
          makeSolidColorLayer("Accent " + (ci + 1), c.accent_hex, cx0, c.y, 6, c.h, 100);
          addTextLayer(cGroup, c.label, cx0 + 26, c.y + 34, 16, c.label_hex, monoFonts, "left", 140, 20);
          addTextLayer(cGroup, c.value, cx0 + 26, c.y + 68, 28, c.value_hex, sansBold, "left", 0, 32);
        }
      }

      // Plain-English Copy group (created directly inside ab at top)
      var tGroup = ab.layerSets.add();
      tGroup.name = "Copy";
      masterDoc.activeLayer = tGroup;

      addTextLayer(tGroup, abSpec.kicker, offsetX + abSpec.text_x, abSpec.kicker_y, 20, abSpec.kicker_hex, monoFonts, abSpec.align, 180, 24);
      addTextLayer(tGroup, abSpec.headline, offsetX + abSpec.text_x, abSpec.head_y, abSpec.head_size, abSpec.head_hex, dispFonts, abSpec.align, -10, abSpec.head_lead);

      if (abSpec.subcopy) {
        addTextLayer(tGroup, abSpec.subcopy, offsetX + abSpec.text_x, abSpec.sub_y, 28, abSpec.sub_hex, abSpec.sub_italic ? dispItFonts : sansFonts, abSpec.align, 10, 38);
      }

      addTextLayer(tGroup, abSpec.footer_left, offsetX + 72, h - 54, 18, abSpec.footer_hex, monoFonts, "left", 120, 22);
      addTextLayer(tGroup, abSpec.footer_right, offsetX + w - 72, h - 54, 20, abSpec.footer_hex, sansBold, "right", 40, 24);

      app.purge(PurgeTarget.HISTORYCACHES);
    }

    try { rootSentinel.remove(); } catch (e) {}

    var psdFile = new File(cfg.out_psd);
    var opts = new PhotoshopSaveOptions();
    opts.layers = true;
    opts.embedColorProfile = true;
    opts.maximizeCompatibility = true;
    masterDoc.saveAs(psdFile, opts, true, Extension.LOWERCASE);
    masterDoc.close(SaveOptions.DONOTSAVECHANGES);

    app.preferences.rulerUnits = oldUnits;
    app.displayDialogs = oldDialogs;
  }

  main();
})();
