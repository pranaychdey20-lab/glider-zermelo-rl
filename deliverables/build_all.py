"""Regenerate every deliverable from results/ and docs/.   python deliverables/build_all.py
Needs: pip install python-pptx python-docx pypandoc_binary (or a system pandoc), pillow, imageio, matplotlib, pandas, pyyaml;
LibreOffice (optional, for the PDF and the table of contents page numbers)."""
import shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))


def run(cmd):
    print(">>", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, cwd=ROOT)


def main():
    py = sys.executable
    if not shutil.which("pandoc"):
        try:
            import pypandoc
            import os
            os.environ["PATH"] = str(Path(pypandoc.get_pandoc_path()).parent) + os.pathsep + os.environ["PATH"]
        except Exception:
            sys.exit("pandoc not found: pip install pypandoc_binary")
    run([py, str(HERE / "diagrams" / "make_diagrams.py")])
    run([py, str(HERE / "extract_frames.py")])
    run([py, str(HERE / "report" / "make_reference.py")])
    run([py, str(HERE / "build_report.py")])
    run([py, str(HERE / "build_deck.py")])
    print("done: older full-length report and deck in deliverables/; the final versions are built by build_final_report.py and build_final_deck.py into READABLE/University files/")


if __name__ == "__main__":
    main()
