import argparse
import subprocess
import sys
import tarfile
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

ORIGINAL = "fd0cba2e18bbfe5e18252e380e4db42faca7ac89"
SHOTS = (
    ("trial", "01-movement"),
    ("footage", "02-food-web"),
    ("family", "03-inheritance"),
    ("comparison", "04-experiment"),
    ("walkthrough", "05-laboratory"),
)


def unpack_modules(data: bytes, destination: Path):
    package = destination / "evolution"
    package.mkdir()
    with tarfile.open(fileobj=BytesIO(data), mode="r:") as archive:
        for member in archive:
            path = Path(member.name)
            if member.isdir() and path == Path("evolution"):
                continue
            if (
                not member.isfile()
                or path.parent != Path("evolution")
                or path.suffix != ".py"
                or not path.stem.isidentifier()
            ):
                raise ValueError(f"Unexpected replay source {member.name!r}")
            with archive.extractfile(member) as source:
                (package / path.name).write_bytes(source.read())


def render_original(directory, pending):
    """Run the original simulations without changing the current checkout."""
    try:
        data = subprocess.check_output(
            [
                "git",
                "--no-lazy-fetch",
                "--no-replace-objects",
                "archive",
                "--format=tar",
                ORIGINAL,
                "evolution",
            ],
            cwd=Path(__file__).resolve().parent,
        )
    except (FileNotFoundError, subprocess.CalledProcessError) as exc:
        raise SystemExit(
            f"Rendering chapter one needs Git and local commit {ORIGINAL[:7]}."
        ) from exc
    with TemporaryDirectory(dir=directory) as work:
        stage = Path(work)
        unpack_modules(data, stage)
        for module, _ in pending:
            subprocess.run(
                [sys.executable, "-E", "-m", f"evolution.{module}"],
                cwd=stage,
                check=True,
            )
        for _, name in pending:
            clip = Path("shots", f"{name}.mp4")
            (stage / clip).replace(directory / clip)
        for result in (stage / "output" / "comparison").glob("*/*"):
            target = directory / result.relative_to(stage)
            target.parent.mkdir(parents=True, exist_ok=True)
            result.replace(target)


def assemble(directory: Path, rebuild=False):
    shots = directory / "shots"
    shots.mkdir(exist_ok=True)
    pending = [
        (module, name)
        for module, name in SHOTS
        if rebuild or not (shots / f"{name}.mp4").is_file()
    ]
    if pending:
        render_original(directory, pending)
    listing = [f"file 'file:{name}.mp4'\n" for _, name in SHOTS]
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-protocol_whitelist",
            "file,pipe",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            "pipe:0",
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            "Evolution.mp4",
        ],
        input="".join(listing),
        text=True,
        cwd=shots,
        check=True,
    )


def main():
    parser = argparse.ArgumentParser(
        description="Join five silent 1080p replay clips in build order."
    )
    parser.add_argument(
        "--rebuild", action="store_true", help="Render all five clips again."
    )
    assemble(Path(__file__).resolve().parent, parser.parse_args().rebuild)


if __name__ == "__main__":
    main()
