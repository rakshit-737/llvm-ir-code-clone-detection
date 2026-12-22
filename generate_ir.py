"""LLVM IR generation script for C source programs.

Discovers C programs inside ``c_programs/``, compiles each independently to
human-readable LLVM textual IR (``.ll``) using Clang, optionally generates an
optimized ``-O2`` variant for supplementary comparison, verifies every output
file is non-empty and syntactically valid, and records compiler metadata.
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from utils import (
    ensure_dir,
    load_config,
    natural_sort_key,
    resolve_path,
    setup_logger,
    write_json,
)


def detect_clang(executable: str = "clang") -> Optional[str]:
    """Locate the Clang executable on PATH or validate an explicit path."""
    path = shutil.which(executable)
    if path:
        return path
    explicit = Path(executable)
    if explicit.is_file():
        return str(explicit)
    return None


def get_clang_version(clang_path: str) -> str:
    """Query the installed Clang version string."""
    proc = subprocess.run(
        [clang_path, "--version"],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    )
    return proc.stdout.strip().splitlines()[0] if proc.stdout.strip() else "unknown"


def compile_c_to_ir(
    clang_path: str,
    c_file: Path,
    ll_file: Path,
    c_standard: str = "c11",
    opt_level: str = "-O0",
    extra_flags: Optional[List[str]] = None,
    syntax_verify: bool = True,
    timeout_seconds: int = 30,
) -> Dict[str, Any]:
    """Compile a single C source file into LLVM textual IR (.ll) and validate it."""
    ensure_dir(ll_file.parent)
    cmd = [
        clang_path,
        f"-std={c_standard}",
        "-S",
        "-emit-llvm",
        opt_level,
        *(extra_flags or []),
        str(c_file),
        "-o",
        str(ll_file),
    ]

    result: Dict[str, Any] = {
        "c_file": c_file.name,
        "ll_file": str(ll_file),
        "opt_level": opt_level,
        "command": " ".join(cmd),
        "success": False,
        "size_bytes": 0,
        "line_count": 0,
        "syntax_valid": None,
        "stderr": "",
    }

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
        result["stderr"] = proc.stderr.strip()
        if proc.returncode != 0:
            return result

        if not ll_file.exists() or ll_file.stat().st_size == 0:
            result["stderr"] = "Output LLVM IR file is missing or empty."
            return result

        content = ll_file.read_text(encoding="utf-8")
        result["size_bytes"] = ll_file.stat().st_size
        result["line_count"] = len(content.splitlines())

        if syntax_verify:
            # Clang's -fsyntax-only applies to C ASTs, not LLVM IR. Verify IR via
            # Clang's IR parser/verifier emitting to os.devnull (cross-platform).
            check_proc = subprocess.run(
                [clang_path, "-x", "ir", "-S", "-emit-llvm", "-Wno-override-module", str(ll_file), "-o", os.devnull],
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                check=False,
            )
            result["syntax_valid"] = check_proc.returncode == 0
            if check_proc.returncode != 0:
                result["stderr"] = f"IR verification failed: {check_proc.stderr.strip()}"
                return result

        result["success"] = True
        return result
    except subprocess.TimeoutExpired:
        result["stderr"] = f"Compilation timed out after {timeout_seconds}s."
        return result
    except OSError as exc:
        result["stderr"] = f"OS error invoking Clang: {exc}"
        return result


def generate_ir_batch(
    c_dir: Path,
    ir_dir: Path,
    clang_exe: str = "clang",
    c_standard: str = "c11",
    opt_level: str = "-O0",
    extra_flags: Optional[List[str]] = None,
    syntax_verify: bool = True,
    timeout_seconds: int = 30,
    metadata_out: Optional[Path] = None,
    logger=None,
) -> Dict[str, Any]:
    """Discover all *.c files in c_dir and emit LLVM IR into ir_dir."""
    if logger is None:
        logger = setup_logger("generate_ir")

    clang_path = detect_clang(clang_exe)
    if clang_path is None:
        raise RuntimeError(
            f"Clang compiler '{clang_exe}' not found on PATH. "
            "Install LLVM/Clang (Linux: sudo dnf/apt install clang; "
            "Windows: winget install LLVM.LLVM) and re-run."
        )

    version_str = get_clang_version(clang_path)
    logger.info("Using compiler: %s (%s)", clang_path, version_str)

    if not c_dir.exists():
        raise FileNotFoundError(f"C programs directory not found: {c_dir}")

    c_files = sorted(c_dir.glob("*.c"), key=natural_sort_key)
    if not c_files:
        raise FileNotFoundError(f"No .c source files found in: {c_dir}")

    ensure_dir(ir_dir)
    logger.info("Discovered %d C source file(s) in %s", len(c_files), c_dir)

    records: List[Dict[str, Any]] = []
    succeeded = 0
    failed = 0

    for c_file in c_files:
        ll_file = ir_dir / f"{c_file.stem}.ll"
        rec = compile_c_to_ir(
            clang_path=clang_path,
            c_file=c_file,
            ll_file=ll_file,
            c_standard=c_standard,
            opt_level=opt_level,
            extra_flags=extra_flags,
            syntax_verify=syntax_verify,
            timeout_seconds=timeout_seconds,
        )
        records.append(rec)
        if rec["success"]:
            succeeded += 1
            logger.info(
                "  [OK]   %s -> %s (%d bytes, %d lines, opt=%s)",
                c_file.name,
                ll_file.name,
                rec["size_bytes"],
                rec["line_count"],
                opt_level,
            )
        else:
            failed += 1
            logger.error("  [FAIL] %s: %s", c_file.name, rec["stderr"])

    summary: Dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "python_version": platform.python_version(),
        "clang_path": clang_path,
        "clang_version": version_str,
        "c_standard": c_standard,
        "opt_level": opt_level,
        "extra_flags": extra_flags or [],
        "c_dir": str(c_dir),
        "ir_dir": str(ir_dir),
        "total_files": len(c_files),
        "succeeded": succeeded,
        "failed": failed,
        "files": records,
    }

    if metadata_out is not None:
        write_json(summary, metadata_out)
        logger.info("Saved IR generation metadata to %s", metadata_out)

    logger.info("IR generation summary (%s): %d succeeded, %d failed.", opt_level, succeeded, failed)
    return summary


def run_from_config(config_path: Optional[str] = None, include_optimized: bool = True) -> Dict[str, Any]:
    """Run primary (-O0) and optional secondary (-O2) IR generation using config.json."""
    cfg = load_config(config_path)
    paths = cfg["paths"]
    comp = cfg["compiler"]
    log_file = resolve_path(paths["logs_dir"]) / "pipeline.log"
    logger = setup_logger("generate_ir", log_file=log_file)

    c_dir = resolve_path(paths["c_programs_dir"])
    ir_dir = resolve_path(paths["llvm_ir_dir"])
    results_dir = resolve_path(paths["results_dir"])

    primary = generate_ir_batch(
        c_dir=c_dir,
        ir_dir=ir_dir,
        clang_exe=comp["executable"],
        c_standard=comp["c_standard"],
        opt_level=comp["primary_opt_level"],
        extra_flags=comp.get("primary_extra_flags", []),
        syntax_verify=comp.get("syntax_verify", True),
        timeout_seconds=comp.get("timeout_seconds", 30),
        metadata_out=results_dir / "ir_generation_metadata.json",
        logger=logger,
    )

    if primary["failed"] > 0:
        raise RuntimeError(f"Primary IR generation failed for {primary['failed']} file(s).")

    output: Dict[str, Any] = {"primary": primary}

    if include_optimized:
        opt_dir = resolve_path(paths["optimized_ir_dir"])
        secondary = generate_ir_batch(
            c_dir=c_dir,
            ir_dir=opt_dir,
            clang_exe=comp["executable"],
            c_standard=comp["c_standard"],
            opt_level="-O2",
            extra_flags=["-fno-discard-value-names"],
            syntax_verify=comp.get("syntax_verify", True),
            timeout_seconds=comp.get("timeout_seconds", 30),
            metadata_out=results_dir / "ir_generation_metadata_O2.json",
            logger=logger,
        )
        output["optimized_O2"] = secondary

    return output


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile C programs into LLVM textual IR (.ll).")
    parser.add_argument("--config", default=None, help="Path to config.json")
    parser.add_argument("--skip-optimized", action="store_true", help="Skip secondary -O2 IR generation.")
    args = parser.parse_args()

    try:
        run_from_config(config_path=args.config, include_optimized=not args.skip_optimized)
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
