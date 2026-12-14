#!/usr/bin/env python3
"""Generate a Word gallery comparing two readable versions of thesis figures 10–16."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "scripts" / "create_thesis_figures.py"
OUTPUT = ROOT / "results" / "thesis_figures" / "Masterarbeit_Grafiken_lesbar_Version_A_und_B.docx"
FIGURES = [
    ("figure10_data_coverage.png", "Figure 10"),
    ("figure11_behaviour_overview.png", "Figure 11"),
    ("figure12_herbivore_profile.png", "Figure 12"),
    ("figure13_community_test_evidence.png", "Figure 13"),
    ("figure14_herbivore_maxn.png", "Figure 14"),
    ("figure15_herbivore_feeding_rate.png", "Figure 15"),
    ("figure16_feeding_vs_interested.png", "Figure 16"),
]


def main() -> None:
    for variant in ("A", "B"):
        subprocess.run(
            [sys.executable, str(GENERATOR), "--variant", variant],
            cwd=ROOT,
            check=True,
        )

    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)

    normal_style = document.styles["Normal"]
    normal_style.font.name = "Arial"
    normal_style.font.size = Pt(9)

    for variant_index, variant in enumerate(("A", "B")):
        heading = document.add_heading(f"Version {variant}", level=1)
        heading.paragraph_format.space_after = Pt(8)
        for figure_index, (filename, label) in enumerate(FIGURES):
            image_path = (
                ROOT
                / "results"
                / "thesis_figures"
                / "readable_versions"
                / f"version_{variant.lower()}"
                / filename
            )
            if not image_path.is_file():
                raise FileNotFoundError(f"Expected generated figure not found: {image_path}")

            image_paragraph = document.add_paragraph()
            image_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            image_paragraph.paragraph_format.space_after = Pt(3)
            image_paragraph.add_run().add_picture(str(image_path), width=Inches(6.35))

            caption = document.add_paragraph(label)
            caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
            caption.paragraph_format.space_after = Pt(0)
            caption.runs[0].font.size = Pt(9)

            if figure_index < len(FIGURES) - 1 or variant_index == 0:
                document.add_page_break()

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document.save(OUTPUT)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
