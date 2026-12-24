/*
 * ext-eyedropper.js
 *
 * Licensed under the MIT License
 *
 * Copyright(c) 2010 Jeff Schiller
 *
 * Image Occlusion Enhanced tweak: the eyedropper now samples the actual
 * BACKGROUND IMAGE pixel under the click and sets it as the fill color
 * (via the IO "Cover fill" panel helpers in svg-editor.js), instead of the
 * original behavior of copying paint from one selected shape to another.
 */

svgEditor.addExtension("eyedropper", function(S) {
		var svgCanvas = svgEditor.canvas;

		function enableTool() {
			// Always keep the eye-dropper enabled — it samples the image, so it
			// does not require a shape to be selected first.
			$('#tool_eyedropper').removeClass('disabled');
		}

		return {
			name: "eyedropper",
			svgicons: "extensions/eyedropper-icon.xml",
			buttons: [{
				id: "tool_eyedropper",
				type: "mode",
				title: "Eye Dropper Tool — click the image to grab that color",
				key: "I",
				events: {
					"click": function() {
						svgCanvas.setMode("eyedropper");
					}
				}
			}],

			selectedChanged: enableTool,
			elementChanged: enableTool,

			mouseDown: function(opts) {
				if (svgCanvas.getMode() != "eyedropper") return;
				// opts.start_x / start_y are in SVG user units, which equal image
				// pixels here (the editor sets the SVG resolution to the image size).
				var hex = (window.ioSampleBgColor
					? window.ioSampleBgColor(opts.start_x, opts.start_y)
					: null);
				if (hex && window.ioPickedColor) {
					window.ioPickedColor(hex);        // Color mode with this color, then back to Select
				} else if (hex && window.ioApplyFill) {
					window.ioApplyFill(hex);
				}
			}
		};
});
