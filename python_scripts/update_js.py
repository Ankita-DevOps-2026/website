#!/usr/bin/env python3
"""
update_js.py
------------
Scans every folder under topics/ and regenerates js/data.js so the
website can render all topics dynamically, with zero hardcoded JS.

Usage:
    python update_js.py

Run this any time you:
    - add a new topic (after create_topic.py)
    - edit/add notes, questions, scenarios, definitions, theoretical questions, images, PDFs, or links

Notes image sizing:
    {{ images/abc.png }}                default size
    {{ images/abc.png width=400 }}      explicit width (px unless a unit is given)
    {{ images/abc.png width=400 height=250 }}
    {{ images/abc.png size=small }}     size keyword: small | medium | large | full
"""

import re
import json
import html
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
TOPICS_DIR = PROJECT_ROOT / "topics"
OUTPUT_FILE = PROJECT_ROOT / "js" / "data.js"

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif"}

# Captures: group(1) = image name/hint, group(2) = optional "key=value key=value" attrs
IMAGE_TAG_PATTERN = re.compile(r"\{\{\s*images/([\w.\-]+)((?:\s+[\w-]+=[^\s}]+)*)\s*\}\}")
ATTR_PATTERN = re.compile(r"([\w-]+)=([^\s}]+)")

QNA_SPLIT_PATTERN = re.compile(r"^\s*\d+\.\s*", re.MULTILINE)
SCENARIO_SPLIT_PATTERN = re.compile(r"(?=^Scenario\s+\d+\s*:)", re.MULTILINE)

VALID_SIZE_KEYWORDS = {"small", "medium", "large", "full"}


def read_all_text(folder: Path) -> str:
    """Concatenate the contents of every .txt file in a folder, sorted by name."""
    if not folder.is_dir():
        return ""
    parts = []
    for txt_file in sorted(folder.glob("*.txt")):
        parts.append(txt_file.read_text(encoding="utf-8"))
    return "\n\n".join(parts)


def find_image_file(images_dir: Path, name_hint: str) -> str | None:
    """
    Resolve a {{ images/name }} reference to an actual file in the images
    folder, whether or not the hint included an extension.
    """
    if not images_dir.is_dir():
        return None

    hinted_path = images_dir / name_hint
    if hinted_path.exists():
        return hinted_path.name

    base_name = Path(name_hint).stem
    for candidate in sorted(images_dir.iterdir()):
        if candidate.suffix.lower() in IMAGE_EXTENSIONS and candidate.stem == base_name:
            return candidate.name

    return None


def parse_image_attrs(attr_str: str) -> dict:
    attrs = {}
    for key, value in ATTR_PATTERN.findall(attr_str or ""):
        attrs[key.lower()] = value
    return attrs


def build_image_tag(topic_name: str, resolved_name: str, attrs: dict) -> str:
    css_classes = ["note-image"]
    style_parts = []

    size_kw = attrs.get("size", "").lower()
    if size_kw in VALID_SIZE_KEYWORDS:
        css_classes.append(f"note-image--{size_kw}")

    for dim in ("width", "height"):
        if dim in attrs:
            value = attrs[dim]
            if re.fullmatch(r"\d+", value):
                value += "px"
            style_parts.append(f"{dim}:{value}")

    class_attr = " ".join(css_classes)
    style_attr = f' style="{"; ".join(style_parts)}"' if style_parts else ""
    src = f"topics/{topic_name}/images/{resolved_name}"
    return (
        f'<img src="{src}" alt="{html.escape(resolved_name)}" '
        f'class="{class_attr}"{style_attr} data-lightbox="true">'
    )


def process_note_text(topic_name: str, raw_text: str, images_dir: Path) -> str:
    """Escape a single note file's text and substitute {{ images/... }} tags."""
    escaped_text = html.escape(raw_text)

    def replace_image_tag(match: re.Match) -> str:
        name_hint = match.group(1)
        attrs = parse_image_attrs(match.group(2))
        resolved_name = find_image_file(images_dir, name_hint)
        if resolved_name is None:
            return f'<span class="missing-image">[missing image: {html.escape(name_hint)}]</span>'
        return build_image_tag(topic_name, resolved_name, attrs)

    return IMAGE_TAG_PATTERN.sub(replace_image_tag, escaped_text).strip()


def title_from_filename(stem: str) -> str:
    return stem.replace("_", " ").replace("-", " ").strip().title()


def build_notes_list(topic_name: str, notes_dir: Path, images_dir: Path) -> list[dict]:
    """
    One box per .txt file in notes/, so a topic's notes don't have to live
    in a single file. Each file is escaped and image-substituted on its own.
    """
    if not notes_dir.is_dir():
        return []

    notes = []
    for txt_file in sorted(notes_dir.glob("*.txt")):
        raw_text = txt_file.read_text(encoding="utf-8")
        if not raw_text.strip():
            continue
        notes.append({
            "slug": txt_file.stem.lower().replace(" ", "-"),
            "title": title_from_filename(txt_file.stem),
            "html": process_note_text(topic_name, raw_text, images_dir),
        })

    return notes


def build_file_sets(folder: Path, item_parser) -> list[dict]:
    """
    One "set" per .txt file in a folder — mirrors build_notes_list, but for
    question/scenario/definition/theoretical_question folders. Each file
    becomes its own named block on the site; item_parser turns that file's
    raw text into a list of item dicts (questions, scenarios, etc).
    """
    if not folder.is_dir():
        return []

    sets = []
    for txt_file in sorted(folder.glob("*.txt")):
        raw_text = txt_file.read_text(encoding="utf-8")
        if not raw_text.strip():
            continue
        items = item_parser(raw_text)
        if not items:
            continue
        sets.append({
            "slug": txt_file.stem.lower().replace(" ", "-"),
            "title": title_from_filename(txt_file.stem),
            "items": items,
        })

    return sets


def parse_qna_text(raw_text: str) -> list[dict]:
    """
    Shared parser for the numbered "1. prompt / Answer: response" format
    used by question/, definition/, and theoretical_question/ files.
    Operates on a single file's text.
    """
    if not raw_text.strip():
        return []

    chunks = QNA_SPLIT_PATTERN.split(raw_text)
    chunks = [c for c in chunks if c.strip()]

    pairs = []
    for chunk in chunks:
        if "Answer:" in chunk:
            prompt_text, response_text = chunk.split("Answer:", 1)
        elif "answer:" in chunk:
            prompt_text, response_text = chunk.split("answer:", 1)
        else:
            prompt_text, response_text = chunk, ""

        prompt = prompt_text.strip()
        response = response_text.strip()
        if prompt:
            pairs.append({"prompt": prompt, "response": response})

    return pairs


def build_question_sets(question_dir: Path) -> list[dict]:
    return build_file_sets(
        question_dir,
        lambda text: [{"question": p["prompt"], "answer": p["response"]} for p in parse_qna_text(text)],
    )


def build_definition_sets(definition_dir: Path) -> list[dict]:
    return build_file_sets(
        definition_dir,
        lambda text: [{"term": p["prompt"], "definition": p["response"]} for p in parse_qna_text(text)],
    )


def build_theoretical_sets(theoretical_dir: Path) -> list[dict]:
    return build_file_sets(
        theoretical_dir,
        lambda text: [{"question": p["prompt"], "answer": p["response"]} for p in parse_qna_text(text)],
    )


def parse_scenario_text(raw_text: str) -> list[dict]:
    """
    Parses one file's worth of "Scenario N: ..." blocks.

    Only the marker line ("Scenario N:") plus the first line of content after
    it are combined into a heading. Everything else is kept completely
    verbatim — no requirements list is extracted, no numbering is added, so
    the author's own bullets/indentation/spacing render exactly as written.
    """
    if not raw_text.strip():
        return []

    blocks = SCENARIO_SPLIT_PATTERN.split(raw_text)
    blocks = [b.strip("\n") for b in blocks if b.strip()]

    scenarios = []
    for block in blocks:
        title_match = re.match(r"^(Scenario\s+\d+)\s*:\s*", block)
        title_num = title_match.group(1) if title_match else "Scenario"
        remainder = block[title_match.end():] if title_match else block

        remainder_lines = remainder.split("\n")
        first_idx = next((i for i, line in enumerate(remainder_lines) if line.strip()), None)

        if first_idx is None:
            heading = title_num
            body = ""
        else:
            heading = f"{title_num}: {remainder_lines[first_idx].strip()}"
            body = "\n".join(remainder_lines[first_idx + 1:]).strip("\n")

        scenarios.append({"heading": heading, "body": body})

    return scenarios


def build_scenario_sets(scenario_dir: Path) -> list[dict]:
    return build_file_sets(scenario_dir, parse_scenario_text)


def list_images(images_dir: Path) -> list[str]:
    if not images_dir.is_dir():
        return []
    return sorted(
        f.name for f in images_dir.iterdir()
        if f.suffix.lower() in IMAGE_EXTENSIONS
    )


def list_pdfs(pdfs_dir: Path) -> list[dict]:
    if not pdfs_dir.is_dir():
        return []
    return [
        {"name": title_from_filename(f.stem), "filename": f.name}
        for f in sorted(pdfs_dir.iterdir())
        if f.suffix.lower() == ".pdf"
    ]


def parse_links(links_dir: Path) -> list[dict]:
    raw_text = read_all_text(links_dir)
    links = []
    for line in raw_text.splitlines():
        line = line.strip()
        if not line or "=" not in line:
            continue
        key, _, url = line.partition("=")
        key = key.strip()
        url = url.strip()
        if not key or not url:
            continue
        display_name = key.replace("_", " ").replace("-", " ").title()
        links.append({"name": display_name, "url": url})
    return links


def build_topic_entry(topic_dir: Path) -> dict:
    topic_name = topic_dir.name
    notes_dir = topic_dir / "notes"
    question_dir = topic_dir / "question"
    scenario_dir = topic_dir / "scenario"
    definition_dir = topic_dir / "definition"
    theoretical_dir = topic_dir / "theoretical_question"
    images_dir = topic_dir / "images"
    pdfs_dir = topic_dir / "pdfs"
    links_dir = topic_dir / "links"

    return {
        "name": topic_name,
        "slug": topic_name.lower().replace(" ", "-"),
        "notes": build_notes_list(topic_name, notes_dir, images_dir),
        "questionSets": build_question_sets(question_dir),
        "scenarioSets": build_scenario_sets(scenario_dir),
        "definitionSets": build_definition_sets(definition_dir),
        "theoreticalSets": build_theoretical_sets(theoretical_dir),
        "images": [
            f"topics/{topic_name}/images/{img}"
            for img in list_images(images_dir)
        ],
        "pdfs": [
            {"name": p["name"], "url": f"topics/{topic_name}/pdfs/{p['filename']}"}
            for p in list_pdfs(pdfs_dir)
        ],
        "links": parse_links(links_dir),
    }


def scan_all_topics() -> list[dict]:
    if not TOPICS_DIR.is_dir():
        print(f"[ERROR] topics/ folder not found at {TOPICS_DIR}")
        return []

    topics = []
    for entry in sorted(TOPICS_DIR.iterdir()):
        if entry.is_dir():
            topics.append(build_topic_entry(entry))
    return topics


def write_data_js(topics: list[dict]) -> None:
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    payload = json.dumps(topics, indent=2, ensure_ascii=False)
    js_content = (
        "// ============================================================\n"
        "// AUTO-GENERATED FILE — do not edit by hand.\n"
        "// Generated by python_scripts/update_js.py\n"
        "// Re-run that script after changing any topic content.\n"
        "// ============================================================\n\n"
        f"const topicsData = {payload};\n"
    )

    OUTPUT_FILE.write_text(js_content, encoding="utf-8")


def main():
    topics = scan_all_topics()
    write_data_js(topics)

    print(f"\n[OK] Scanned {len(topics)} topic(s):")
    for t in topics:
        q_total = sum(len(s["items"]) for s in t["questionSets"])
        sc_total = sum(len(s["items"]) for s in t["scenarioSets"])
        def_total = sum(len(s["items"]) for s in t["definitionSets"])
        theo_total = sum(len(s["items"]) for s in t["theoreticalSets"])
        print(
            f"  - {t['name']}: "
            f"{len(t['notes'])} note file(s), "
            f"{q_total} question(s) across {len(t['questionSets'])} file(s), "
            f"{sc_total} scenario(s) across {len(t['scenarioSets'])} file(s), "
            f"{def_total} definition(s) across {len(t['definitionSets'])} file(s), "
            f"{theo_total} theoretical question(s) across {len(t['theoreticalSets'])} file(s), "
            f"{len(t['images'])} image(s), "
            f"{len(t['pdfs'])} pdf(s), "
            f"{len(t['links'])} link(s)"
        )

    print(f"\n[OK] js/data.js written to: {OUTPUT_FILE}")
    print("Refresh index.html in your browser to see the changes.\n")


if __name__ == "__main__":
    main()
