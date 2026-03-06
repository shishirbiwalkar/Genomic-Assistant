from __future__ import annotations

import argparse
import gzip
from pathlib import Path

import requests

from src.assistant.utils import Provenance, sha256_file, utc_now_iso, write_json


CLINVAR_VARIANT_SUMMARY_URL = (
    "https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/variant_summary.txt.gz"
)


def download_clinvar_variant_summary(out_dir: Path, force: bool = False) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    gz_path = out_dir / "variant_summary.txt.gz"
    txt_path = out_dir / "variant_summary.txt"
    prov_path = out_dir / "variant_summary.provenance.json"

    if gz_path.exists() and (not force):
        # keep existing file; still ensure txt exists for downstream
        if not txt_path.exists():
            with gzip.open(gz_path, "rb") as f_in, txt_path.open("wb") as f_out:
                f_out.write(f_in.read())
        return gz_path, txt_path

    r = requests.get(CLINVAR_VARIANT_SUMMARY_URL, stream=True, timeout=60)
    r.raise_for_status()
    with gz_path.open("wb") as f:
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            if chunk:
                f.write(chunk)

    with gzip.open(gz_path, "rb") as f_in, txt_path.open("wb") as f_out:
        f_out.write(f_in.read())

    prov = Provenance(
        dataset="clinvar_variant_summary",
        source_url=CLINVAR_VARIANT_SUMMARY_URL,
        downloaded_at_utc=utc_now_iso(),
        sha256=sha256_file(gz_path),
        local_path=str(gz_path),
        notes="Downloaded from NCBI ClinVar FTP; keep raw gz for reproducibility.",
    )
    write_json(prov_path, prov.to_dict())
    return gz_path, txt_path


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument(
        "--out-dir",
        type=Path,
        default=Path("data/raw/clinvar"),
        help="Output directory for ClinVar files",
    )
    p.add_argument("--force", action="store_true", help="Re-download even if present")
    args = p.parse_args()

    gz_path, txt_path = download_clinvar_variant_summary(args.out_dir, force=args.force)
    print(f"Saved: {gz_path}")
    print(f"Expanded: {txt_path}")


if __name__ == "__main__":
    main()

