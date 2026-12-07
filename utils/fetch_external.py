# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "pyyaml>=6.0",
#     "rdflib>=7.0",
#     "typer>=0.12",
# ]
# ///
"""Fetch and normalize external RDF/SKOS vocabularies listed in external/sources.yaml."""

from __future__ import annotations

import urllib.request
from pathlib import Path
from typing import Optional

import rdflib
import typer
import yaml

app = typer.Typer(help="Manage external vocabulary references and local cache.")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = REPO_ROOT / "external" / "sources.yaml"
DEFAULT_CACHE_DIR = REPO_ROOT / "external" / "cache"


def load_manifest(manifest_path: Path) -> dict:
    """Load external vocabulary definitions from YAML manifest."""
    if not manifest_path.exists():
        typer.echo(f"Manifest not found: {manifest_path}", err=True)
        raise typer.Exit(code=1)
    data = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
    return data.get("vocabularies", {})


def fetch_and_normalize(vocab_id: str, entry: dict, cache_dir: Path) -> Path:
    """Download an external vocabulary and serialize it as Turtle."""
    url = entry.get("url")
    if not url:
        raise ValueError(f"Vocabulary '{vocab_id}' has no 'url' configured.")

    rdf_format = entry.get("format", "turtle")
    req = urllib.request.Request(
        url,
        headers={"Accept": "text/turtle, application/rdf+xml;q=0.9, */*;q=0.8"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw_data = resp.read()

    graph = rdflib.Graph()
    graph.parse(data=raw_data, format=rdf_format)

    cache_dir.mkdir(parents=True, exist_ok=True)
    out_path = cache_dir / f"{vocab_id}.ttl"
    graph.serialize(destination=str(out_path), format="turtle")
    return out_path


@app.command()
def main(
    manifest: Path = typer.Option(
        DEFAULT_MANIFEST, "--manifest", "-m", help="Path to sources.yaml manifest."
    ),
    cache_dir: Path = typer.Option(
        DEFAULT_CACHE_DIR, "--cache-dir", "-c", help="Directory for cached Turtle files."
    ),
    name: Optional[str] = typer.Option(
        None, "--name", "-n", help="Fetch only this vocabulary ID."
    ),
    list_only: bool = typer.Option(
        False, "--list", "-l", help="List configured external vocabularies and exit."
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Show what would be fetched without downloading."
    ),
) -> None:
    """Fetch external vocabularies configured with mode: pull (or named via --name)."""
    vocabs = load_manifest(manifest)

    if list_only:
        for vocab_id, entry in vocabs.items():
            mode = entry.get("mode", "reference")
            prefix = entry.get("prefix", "-")
            ns = entry.get("namespace", "")
            typer.echo(f"{vocab_id} [{mode}] ({prefix}: {ns})")
        return

    targets = (
        {name: vocabs[name]}
        if name and name in vocabs
        else {k: v for k, v in vocabs.items() if v.get("mode") == "pull"}
    )

    if name and name not in vocabs:
        typer.echo(f"Unknown vocabulary '{name}' in {manifest}", err=True)
        raise typer.Exit(code=1)

    if not targets:
        typer.echo("No vocabularies to fetch.")
        return

    for vocab_id, entry in targets.items():
        url = entry.get("url")
        if dry_run:
            typer.echo(f"[dry-run] Would fetch {vocab_id} from {url} -> {cache_dir / f'{vocab_id}.ttl'}")
            continue
        typer.echo(f"Fetching {vocab_id} from {url}...")
        out_path = fetch_and_normalize(vocab_id, entry, cache_dir)
        typer.echo(f"Saved {out_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    app()
