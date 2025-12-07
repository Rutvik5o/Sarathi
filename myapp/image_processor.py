import os
import PIL.Image
import PIL.ImageDraw
from PIL import ImageFilter
from rembg import remove


def process_image_for_product(input_path, output_path):
    """
    New Logic: Removes background, adds gradient canvas, and drop shadow.
    """
    print(f"   ↓️ Processing: {input_path}")

    try:
        # 1. Open and remove background
        input_img = PIL.Image.open(input_path)
        product_object_transparent = remove(input_img).convert("RGBA")

        # Get original dimensions
        obj_width, obj_height = product_object_transparent.size

        # --- DYNAMIC SIZING CALCULATIONS ---
        # Calculate Margins (10% margins)
        canvas_side_margin = int(obj_width * 0.10)
        canvas_top_margin = int(obj_height * 0.10)
        canvas_bottom_margin = int(obj_height * 0.10)

        # --- Background Color Logic (From Notebook) ---
        pixels = product_object_transparent.getdata()
        r_total, g_total, b_total, count = 0, 0, 0, 0

        # Sample pixels to determine brightness
        # (Optimization: We step through pixels to avoid checking millions of them)
        step = max(1, len(pixels) // 1000)
        for i in range(0, len(pixels), step):
            r, g, b, a = pixels[i]
            if a > 128:
                r_total += r;
                g_total += g;
                b_total += b;
                count += 1

        bg_color = (255, 250, 245)  # Default Off-white

        if count > 0:
            avg_r, avg_g, avg_b = r_total / count, g_total / count, b_total / count
            object_luminance = (0.299 * avg_r + 0.587 * avg_g + 0.114 * avg_b)
            if object_luminance < 128:
                # If object is dark, use light background
                bg_colors = [(255, 250, 245), (245, 245, 220), (240, 248, 255)]
            else:
                # If object is light, use dark background
                bg_colors = [(45, 52, 54), (71, 71, 71), (47, 54, 64)]
            bg_color = bg_colors[0]

        # --- Final Canvas Dimensions ---
        final_canvas_width = obj_width + (canvas_side_margin * 2)
        final_canvas_height = (canvas_top_margin + obj_height + canvas_bottom_margin)

        # Create Canvas
        background_canvas = PIL.Image.new("RGB", (final_canvas_width, final_canvas_height), bg_color)
        draw = PIL.ImageDraw.Draw(background_canvas)

        # Add gradient (From Notebook)
        for i in range(final_canvas_height):
            shade_factor = 1 - (i / final_canvas_height) * 0.15
            gradient_color = tuple(int(c * shade_factor) for c in bg_color)
            draw.line([(0, i), (final_canvas_width, i)], fill=gradient_color)

        # --- DRAWING ELEMENTS ---

        # Product Position (Middle)
        obj_x = (final_canvas_width - obj_width) // 2
        obj_y = canvas_top_margin

        # Shadow Logic
        blur_radius = 20
        shadow_alpha = product_object_transparent.split()[-1]
        shadow_blur = shadow_alpha.filter(ImageFilter.GaussianBlur(blur_radius))
        shadow_img = PIL.Image.new("RGBA", shadow_blur.size)

        # Make shadow black with transparency
        shadow_data = [(0, 0, 0, int(a * 0.3)) for a in shadow_blur.getdata()]
        shadow_img.putdata(shadow_data)

        # Paste Shadow (Offset slightly)
        shadow_offset = int(obj_width * 0.02)
        background_canvas.paste(shadow_img, (obj_x + shadow_offset, obj_y + shadow_offset), shadow_img)

        # Paste Object
        background_canvas.paste(product_object_transparent, (obj_x, obj_y), product_object_transparent)

        # Save Result
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        background_canvas.save(output_path, quality=95)
        print(f"   ✅ Processed Image Saved: {output_path}")
        return True

    except Exception as e:
        print(f"   ❌ Error processing image: {str(e)}")
        return False