"""Convenience entrypoint for the full research pipeline."""

from __future__ import annotations

import argparse
import subprocess


def run(command: list[str]) -> None:
    print("Running:", " ".join(command))
    subprocess.run(command, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--cache-dir", default="artifacts/hf_cache")
    args = parser.parse_args()

    run(["python", "-m", "research_workspace.curate_benchmark"])
    run(
        [
            "python",
            "-m",
            "research_workspace.talkie_eval",
            "--device",
            args.device,
            "--cache-dir",
            args.cache_dir,
        ]
    )
    run(["python", "-m", "research_workspace.analyze_results"])


if __name__ == "__main__":
    main()
