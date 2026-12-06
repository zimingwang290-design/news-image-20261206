import os
from PIL import Image, ImageDraw, ImageFont

def get_font(path, size):
    return ImageFont.truetype(path, size)

def wrap_text(draw, text, font, max_width, max_lines, min_font_size=10):
    # If text doesn't fit within max_lines or max_width, reduce font size
    current_size = font.size
    while current_size >= min_font_size:
        f = ImageFont.truetype(font.path, current_size)
        words = text.split()
        lines = []
        current_line = []
        for word in words:
            test_line = " ".join(current_line + [word])
            # textbbox returns (left, top, right, bottom)
            bbox = draw.textbbox((0, 0), test_line, font=f)
            w = bbox[2] - bbox[0]
            if w <= max_width or not current_line:
                current_line.append(word)
            else:
                lines.append(" ".join(current_line))
                current_line = [word]
        if current_line:
            lines.append(" ".join(current_line))
        
        if len(lines) <= max_lines:
            # Check if any individual line exceeds max_width
            ok = True
            for line in lines:
                bbox = draw.textbbox((0, 0), line, font=f)
                if (bbox[2] - bbox[0]) > max_width:
                    ok = False
                    break
            if ok:
                return f, lines
        current_size -= 2
    # Fallback to min font size with forced truncation/wrap if needed
    f = ImageFont.truetype(font.path, max(min_font_size, current_size))
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=f)
        if (bbox[2] - bbox[0]) <= max_width or not current_line:
            current_line.append(word)
        else:
            lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return f, lines[:max_lines]

def main():
    width, height = 1024, 1024
    img = Image.new("RGB", (width, height), color="#f7f2e7")
    draw = ImageDraw.Draw(img)

    bold_font_path = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
    reg_font_path = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"

    # 1. Kicker at y=26: "THE WORLD IN ONE DAY", NotoSans-Bold 15, red (#b03a2e)
    font_kicker = get_font(bold_font_path, 15)
    draw.text((40, 26), "THE WORLD IN ONE DAY", fill="#b03a2e", font=font_kicker)

    # 2. Date block: "Sunday" NotoSans-Bold 46 ink at y=50; "6 December 2026" NotoSans-Bold 54 ink at y=98
    font_sunday = get_font(bold_font_path, 46)
    font_date = get_font(bold_font_path, 54)
    draw.text((40, 50), "Sunday", fill="#1a1a1a", font=font_sunday)
    draw.text((40, 98), "6 December 2026", fill="#1a1a1a", font=font_date)

    # Horizontal rule at y=166 across content width (x=40 to 984)
    draw.rectangle([40, 166, 984, 168], fill="#1a1a1a")

    # 3. Lead story panel: y=180 to y=324, fill #f5e8e5, 2 px red outline (#b03a2e)
    draw.rectangle([40, 180, 984, 324], fill="#f5e8e5", outline="#b03a2e", width=2)

    # Inside lead panel: large red "1" (NotoSans-Bold 68) at left (e.g. x=65, y=190)
    font_lead_num = get_font(bold_font_path, 68)
    draw.text((65, 192), "1", fill="#b03a2e", font=font_lead_num)

    # Text block starts at x=150 inside lead panel
    lead_x = 150
    lead_y = 192
    lead_avail_width = 984 - 20 - lead_x  # up to ~964

    # Tag: PAKISTAN (NotoSans-Bold 14, red)
    font_tag = get_font(bold_font_path, 14)
    draw.text((lead_x, lead_y), "PAKISTAN", fill="#b03a2e", font=font_tag)

    # Headline: NotoSans-Bold 30 ink
    font_lead_head = get_font(bold_font_path, 30)
    lead_head_text = "Eight hostages killed in attack on Reko Diq mine"
    f_lh, lh_lines = wrap_text(draw, lead_head_text, font_lead_head, lead_avail_width, max_lines=3, min_font_size=18)
    
    current_y = lead_y + 20
    for line in lh_lines:
        draw.text((lead_x, current_y), line, fill="#1a1a1a", font=f_lh)
        bbox = draw.textbbox((0, 0), line, font=f_lh)
        current_y += (bbox[3] - bbox[1]) + 4

    # Detail: NotoSans-Regular 18 ink
    font_lead_det = get_font(reg_font_path, 18)
    lead_det_text = "Separatist gunmen stormed the copper-and-gold project in Balochistan; the eight hostages were killed in the assault."
    f_ld, ld_lines = wrap_text(draw, lead_det_text, font_lead_det, lead_avail_width, max_lines=4, min_font_size=12)
    current_y += 2
    for line in ld_lines:
        draw.text((lead_x, current_y), line, fill="#1a1a1a", font=f_ld)
        bbox = draw.textbbox((0, 0), line, font=f_ld)
        current_y += (bbox[3] - bbox[1]) + 3

    # 4. Grid: 2 rows x 3 columns, from y=344 to y=884.
    # Col width ~304 px with 16 px gutters.
    # Margins: x=40 to 984 (total 944 width = 3 * 304 + 2 * 16 = 912 + 32 = 944).
    # Columns:
    # Col 0: 40 to 344
    # Col 1: 360 to 664
    # Col 2: 680 to 984
    col_width = 304
    col_xs = [40, 360, 680]

    # Rows: y=344 to y=884 (total height 540). Two rows -> each row height = 270.
    # Row 0: y=344 to 614, Row 1: y=614 to 884
    row_ys = [344, 614, 884]

    cells_data = [
        ("2 · UNITED STATES", "U.S. military executes Fort Hood gunman", "Nidal Hasan dies by firing squad in Texas — the first U.S. military execution since 1961."),
        ("3 · GAZA", "Israel says it killed Hamas military chief", "Israel announces the killing of Hamas's military chief in Gaza as fighting grinds on."),
        ("4 · UKRAINE", "CIA: Putin unlikely to seek peace before spring", "CIA chief John Ratcliffe says Russia's president will wait out the winter before any Ukraine diplomacy."),
        ("5 · CHINA", "Tunnel fire kills 26 in Fujian", "A vehicle caught fire inside an expressway tunnel in eastern China, killing at least 26 people."),
        ("6 · TECHNOLOGY", "AI finds cracks in internet encryption", "OpenAI and Anthropic say their models independently found flaws in the maths behind online encryption."),
        ("7 · AUSTRALIA", "Under-16s shut out of social media", "Australia's ban on social media for under-16s takes hold, hitting about 1.5 million accounts."),
    ]

    font_grid_tag = get_font(bold_font_path, 13)
    font_grid_head = get_font(bold_font_path, 22)
    font_grid_det = get_font(reg_font_path, 16)

    for idx, (tag, headline, detail) in enumerate(cells_data):
        r = idx // 3
        c = idx % 3
        x = col_xs[c]
        y = row_ys[r] + 10  # inner padding top

        # Draw tag
        draw.text((x, y), tag, fill="#b03a2e", font=font_grid_tag)
        y += 18

        # Headline (max 3 lines)
        f_gh, gh_lines = wrap_text(draw, headline, font_grid_head, col_width, max_lines=3, min_font_size=14)
        for line in gh_lines:
            draw.text((x, y), line, fill="#1a1a1a", font=f_gh)
            bbox = draw.textbbox((0, 0), line, font=f_gh)
            y += (bbox[3] - bbox[1]) + 3

        y += 4
        # Detail (max 4 lines)
        f_gd, gd_lines = wrap_text(draw, detail, font_grid_det, col_width, max_lines=4, min_font_size=11)
        for line in gd_lines:
            draw.text((x, y), line, fill="#1a1a1a", font=f_gd)
            bbox = draw.textbbox((0, 0), line, font=f_gd)
            y += (bbox[3] - bbox[1]) + 2

    # Draw thin 1 px light rule (#d8cfba) between two rows and between columns
    # Horizontal divider at y=614
    draw.rectangle([40, 614, 984, 615], fill="#d8cfba")
    # Vertical dividers at x=348 (between col 0 and 1) and x=672 (between col 1 and 2)
    draw.rectangle([348, 344, 349, 884], fill="#d8cfba")
    draw.rectangle([672, 344, 673, 884], fill="#d8cfba")

    # 5. Market strip: dark band y=900 to y=956, fill #1a1a1a
    draw.rectangle([40, 900, 984, 956], fill="#1a1a1a")
    # Text in paper colour #f7f2e7, NotoSans-Bold 20
    # MARKETS in red #e0785f
    font_market = get_font(bold_font_path, 20)
    # We can draw "MARKETS" in #e0785f and the rest in #f7f2e7
    market_x = 60
    market_y = 916
    draw.text((market_x, market_y), "MARKETS", fill="#e0785f", font=font_market)
    bbox_m = draw.textbbox((0, 0), "MARKETS   ", font=font_market)
    rest_text = "BITCOIN $43,690 -3.0%    S&P 500 7,297 -1.5%    GOLD $3,783 +0.3%"
    draw.text((market_x + (bbox_m[2] - bbox_m[0]), market_y), rest_text, fill="#f7f2e7", font=font_market)

    # 6. Footer at y=972: "Sunday 6 December 2026 · One day's world news, drawn from the day's reporting" NotoSans-Regular 13, ink.
    font_footer = get_font(reg_font_path, 13)
    draw.text((40, 972), "Sunday 6 December 2026 · One day's world news, drawn from the day's reporting", fill="#1a1a1a", font=font_footer)

    output_path = "entry.png"
    img.save(output_path, "PNG")

    file_size = os.path.getsize(output_path)
    print(f"File size: {file_size} bytes")
    print(f"Dimensions: {img.size[0]}x{img.size[1]}")
    print(f"DONE {file_size} {img.size[0]}x{img.size[1]}")

if __name__ == "__main__":
    main()
