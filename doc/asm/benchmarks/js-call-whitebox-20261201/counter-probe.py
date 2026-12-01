#!/usr/bin/env python3
"""Read process instruction/cycle deltas around the accompanying JS loop."""
import ctypes
import ctypes.util
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys

SDK_HEADER = Path(
    "/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk"
    "/usr/include/sys/resource.h"
)
declaration = SDK_HEADER.read_text().split("struct rusage_info_v4 {")[1].split("};")[0]
field_names = re.findall(r"uint64_t\s+(\w+);", declaration)


class Usage(ctypes.Structure):
    _fields_ = [("ri_uuid", ctypes.c_ubyte * 16)] + [
        (name, ctypes.c_uint64) for name in field_names
    ]


if len(field_names) != 35 or ctypes.sizeof(Usage) != 296:
    raise RuntimeError("Unexpected SDK rusage_info_v4 layout")

libproc = ctypes.CDLL(ctypes.util.find_library("proc"), use_errno=True)
libproc.proc_pid_rusage.argtypes = (
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_void_p,
)
libproc.proc_pid_rusage.restype = ctypes.c_int


def snapshot(pid):
    usage = Usage()
    if libproc.proc_pid_rusage(pid, 4, ctypes.byref(usage)):
        raise OSError(ctypes.get_errno(), "proc_pid_rusage")
    return usage


def wait_for_stop(process):
    _, status = os.waitpid(process.pid, os.WUNTRACED)
    if not os.WIFSTOPPED(status):
        output, error = process.communicate(timeout=5)
        raise RuntimeError("Benchmark exited before counter boundary\n" + output + error)


def measure(binary):
    case = Path(__file__).with_name("cycles-loop.js")
    process = subprocess.Popen(
        [str(binary), "--std", str(case.resolve())],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        wait_for_stop(process)
        start = snapshot(process.pid)
        os.kill(process.pid, signal.SIGCONT)
        wait_for_stop(process)
        end = snapshot(process.pid)
        os.kill(process.pid, signal.SIGCONT)
        output, error = process.communicate(timeout=5)
        if process.returncode:
            raise RuntimeError(error)
        result = json.loads(output)
        if result["crc"] != 4194304:
            raise RuntimeError("Unexpected workload checksum")
        instructions = end.ri_instructions - start.ri_instructions
        cycles = end.ri_cycles - start.ri_cycles
        if instructions <= 0 or cycles <= 0:
            raise RuntimeError("Process instruction/cycle counters unavailable")
        result.update(
            binary=str(binary),
            sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
            iterations=8388608,
            instructions=instructions,
            cycles=cycles,
            cycles_per_instruction=cycles / instructions,
            instructions_per_iteration=instructions / 8388608,
            cycles_per_iteration=cycles / 8388608,
        )
        return result
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Provide the path to a QuickJS executable")
    print(json.dumps(measure(Path(sys.argv[1]).resolve()), indent=2))
