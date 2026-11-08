# Workspace-local AArch64 Linux cross toolchain

Downloaded from the official Debian trixie archive at
`https://deb.debian.org/debian`, using APT's signed repository metadata and
the installed Debian archive keyring. APT downloaded 35 packages, 53.2 MB.
The packages were extracted into this directory, not installed system-wide.

## Use

```sh
CROSS_PREFIX=/workspace/scratch/027ea8520468/cross-toolchain/bin/aarch64-linux-gnu-
"${CROSS_PREFIX}gcc" --version
"${CROSS_PREFIX}gcc" source.c -o program-aarch64
```

For the QuickJS Makefile, pass:

```sh
make CROSS_PREFIX=/workspace/scratch/027ea8520468/cross-toolchain/bin/aarch64-linux-gnu- CONFIG_ASM_AARCH64=y
```

Use a clean, dedicated build directory/copy so host and ARM64 object files
cannot be mixed. This command is usage guidance; the compiler provisioning
task did not build or run the changing QuickJS implementation.

The wrappers in `bin/` add the local sysroot for GCC/CPP/ld and expose only
the architecture-specific host binutils shared libraries via `host-libs/`.
They do not replace the host libc or modify the system library search setup.

- GCC: 14.2.0 (Debian 14.2.0-19), target `aarch64-linux-gnu`.
- Binutils: 2.44.
- Target libc: ARM64 glibc 2.41 (`2.41-11cross1`).
- Target development headers: libc6-dev-arm64-cross and
  linux-libc-dev-arm64-cross (`6.12.38-1cross1`).
- Exact downloaded package versions: `packages.txt`.
- SHA-256 fingerprints of all downloaded packages: `package-sha256.txt`.
- Downloaded, APT-verified repository metadata: `apt/lists/`.
- Downloaded package archives: `apt/cache/archives/`.

## Download and extraction commands used

The APT configuration in `apt/apt.conf` redirects package lists, downloads,
and its empty package-state file into the workspace. Its source list is:

```text
deb [arch=amd64 signed-by=/usr/share/keyrings/debian-archive-keyring.gpg] https://deb.debian.org/debian trixie main
```

From `/workspace/scratch/027ea8520468`:

```sh
APT_CONFIG="$PWD/cross-toolchain/apt/apt.conf" apt-get update
APT_CONFIG="$PWD/cross-toolchain/apt/apt.conf" apt-get \
  --download-only --no-install-recommends --assume-yes \
  install gcc-aarch64-linux-gnu libc6-dev-arm64-cross
for package in cross-toolchain/apt/cache/archives/*.deb; do
  dpkg-deb -x "$package" cross-toolchain/sysroot
done
```

APT's local configuration emitted only a harmless warning about the disabled
`/etc/apt/-/` configuration directory; downloads and signature checks passed.
No permission or network denial occurred.

## Compile/link smoke validation

```sh
cross-toolchain/bin/aarch64-linux-gnu-gcc cross-toolchain/hello.c \
  -o cross-toolchain/hello-aarch64-wrapped -lm -lpthread
file cross-toolchain/hello-aarch64-wrapped
readelf -h -l cross-toolchain/hello-aarch64-wrapped
```

Compilation and linking completed with exit status 0. The source includes
stdio, stdlib, math, and pthread headers, and calls `puts`.
The result is an ELF64 little-endian AArch64 PIE executable with interpreter
`/lib/ld-linux-aarch64.so.1`. No ARM64 executable was run. No emulator was
installed. No runtime test, performance test, or BOLT step was performed.

An initial direct invocation without the wrapper located GCC and its target
headers but failed because binutils' private host shared libraries were not
on the loader search path. The wrapper supplies that local path and the
sysroot. The wrapped compile/link command above passed.
