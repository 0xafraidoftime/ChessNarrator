def commentary_to_markdown(headers, sections):
    white = headers.get("White", "White")
    black = headers.get("Black", "Black")
    result = headers.get("Result", "*")
    event = headers.get("Event", "Chess game")
    date = headers.get("Date", "")
    lines = [
        f"# {white} vs {black}",
        "",
        f"**{event}**  ",
        f"**Date:** {date or 'Unknown'}  ",
        f"**Result:** {result}",
        "",
        "## Game commentary",
        "",
    ]
    for section in sections:
        lines.extend([f"### {section['title']}", "", section["commentary"], ""])
    return "\n".join(lines)
