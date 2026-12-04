# xavier-forall

**Meta-repository and release-hygiene hub** tracking every open-source repository,
fork, and component in the **NVIDIA Jetson AGX Xavier (`Tegra194` / `GV11B sm_72`)**
modern Linux + CUDA + AI ecosystem.

> **Disclaimer:** NVIDIA, Jetson, Xavier, Volta, CUDA, NVML, nvidia-smi, and Tegra
> are trademarks of NVIDIA Corporation. This independent project is not affiliated
> with or endorsed by NVIDIA Corporation and **never redistributes proprietary NVIDIA
> binaries, `.deb` packages, firmware blobs, or CUDA SDK headers**. Third-party vendor
> inputs remain strictly fetch-only under upstream EULAs (`NOTICE`).

See **[COVERAGE.md](./COVERAGE.md)** for the full feature, implementation, progress,
and known-gaps tracker across the OS, kernel, CUDA stack, serving tools, and `nvdriver`.

---

## Architecture Overview

```mermaid
flowchart TD
    HW["Jetson AGX Xavier Hardware (Tegra194 ARM64 + Volta GV11B sm_72)"]
    KERNEL["Mainline Linux 7.3.6-xavier1-gpu / 6.18.63 LTS + OOT Display/GPU"]
    OS["xavier-os (Clean Arch Linux ARM Recipes, PKGBUILDs, Fetch-Only EULA Gates)"]
    DEV["xavier-dev (Monorepo Workbench & Validation Suites)"]
    CUDA["volta-forever (CUDA 13.0.2 / bf16tc / ABI Translation on CUDA 12.6)"]
    NVDRV["nvdriver (Open Rust PCIe + Live GV11B Driver without libcuda)"]
    TOOLS["Native Userspace: xavier-nvml, xcufile (GDS), xavier-media, xavier-power"]
    AI["AI & Serving: llama.cpp, TensorFold, xavier_lite (sm_72 W4A16)"]

    HW --> KERNEL
    KERNEL --> OS
    DEV --> OS
    OS --> CUDA
    KERNEL --> NVDRV
    OS --> TOOLS
    CUDA --> AI
    TOOLS --> AI
```

---

## Active Repositories

| Repository | Role | Visibility | Primary Branch | License |
|---|---|---|---|---|
| `BlivionIaG/xavier-forall` | Meta-manifest, compatibility matrix, cross-repo CLI & license gate | Public | `main` | Apache-2.0 |
| `BlivionIaG/xavier-dev` | Maintainer workbench, mainline kernel patches, validation & scrubbed engineering reports | Public | `main` | Apache-2.0 / GPL-2.0 |
| `BlivionIaG/xavier-os` | Scrubbed Arch Linux ARM distribution recipes & package lock/manifest | Public | `main` | Apache-2.0 / GPL-2.0 |
| `BlivionIaG/volta-forever` | Fork of `nbald/volta-forever`: CUDA 13.0 + `bf16tc` + `sm_72` proxy & ABI bridge | Public | `feat/aarch64-xavier-sm72` | Apache-2.0 / LGPL-2.1 |
| `BlivionIaG/nvdriver` | Fork of `nvdriver/nvdriver`: ARM64 PCIe + internal `GV11B` Linux 7.3 Rust driver (live-verified Stages 0–5 + `nvdriver_cuda` shim) | Public | `feat/arm64-xavier-gv11b` | MIT / Apache-2.0 / GPL-2.0 |
| `BlivionIaG/TensorFold` | Fork of `ashhart/TensorFold`: Volta `sm_72` inference compute & kernels | Public | `feat/xavier-sm72-lfm3-omni` | Apache-2.0 |
| `BlivionIaG/xavier-nvml` | Clean-room `libnvidia-ml.so.1` & `nvidia-smi` (0 MiB CMA cost) | Public | `main` | Apache-2.0 |
| `BlivionIaG/xcufile` | Clean-room synchronous GPUDirect Storage (`cuFile*`) client over `nvidia-fs` | Public | `main` | Apache-2.0 |
| `BlivionIaG/xavier-tools` | Native V4L2 M2M `NVENC`/`NVDEC`/`VIC` CLI + mainline power/fan/EMC stack | Public | `main` | Apache-2.0 |
| `BlivionIaG/xavier-lite` | PagedAttention-lite W4A16 inference server with native `sm_72` kernels | Public | `main` | Apache-2.0 |

---

## Standalone Split-Outs (Published & License-Audited)

All 4 standalone extractions are **public** repositories with clean git histories passing `bin/xavier-forall audit-license --check-history` (0 findings):

| Target Repository | Source in `xavier-dev` | License | Scope | Gate |
|---|---|---|---|---|
| `BlivionIaG/xavier-nvml` | `xavier_os/nvml/` | Apache-2.0 | Clean-room `libnvidia-ml.so.1` & `nvidia-smi` (0 MiB CMA cost) | `published-public-audited` |
| `BlivionIaG/xcufile` | `xavier_os/gds/xcufile/` | Apache-2.0 | Clean-room synchronous GPUDirect Storage (`cuFile*`) client over `nvidia-fs` | `published-public-audited` |
| `BlivionIaG/xavier-tools` | `xavier_os/{media,scripts/media,scripts/power}/` | Apache-2.0 | Native V4L2 M2M `NVENC`/`NVDEC`/`VIC` CLI + mainline power/fan/EMC stack | `published-public-audited` |
| `BlivionIaG/xavier-lite` | `xavier_lite/` | Apache-2.0 | PagedAttention-lite W4A16 inference server with native `sm_72` kernels | `published-public-audited` |

---

## Baseline Compatibility Matrix

| Layer | Verified Baseline | Notes |
|---|---|---|
| Kernel (Default) | Mainline `7.3.6-xavier1-gpu` | LTS rollback: `6.18.63-xavier3-gpu`; 64 KiB GDS kernel: `7.3.6-xavier4k-gpu` |
| Firmware / BSP | JetPack 5.1.7 / L4T R35.6.5 | UEFI boot, `MODE_15W_DESKTOP` default |
| GPU Userland & Compute | Isolated L4T R36.5.2 + CUDA `12.6.85` | Optional CUDA `13.0.2` toolchain via `volta-forever` |
| Hardware Video | V4L2 M2M `NVENC` (`H.264`/`HEVC`/`VP9`) + `NVDEC` + `VIC` | Fetch-only isolated runtime under `/opt/xavier-media/r36` |
| Power / Thermal / EMC | `xavier-power`, `xavier-fancontrol`, `xavier-powerd`, `xavier-smi` | Sysfs/devfreq/INA3221/pwmfan + opt-in adaptive EMC scaling |
| Telemetry & Open Driver | `xavier-nvml` (`12.540.5.0`) + `nvdriver` (`GV11B`) | Zero-CMA NVML; Rust Kbuild + 8-gate live `/dev/nvgpu` runner |

---

## CLI Usage

Set `XAVIER_WORKSPACE_ROOT` to the parent folder containing your local clones
(defaults to the parent directory of `xavier-forall`).

```bash
# Show branch, HEAD, clean/dirty state, and upstream tracking across all local clones
./bin/xavier-forall status

# Query open upstream/fork PRs & issues via gh
./bin/xavier-forall pr-status

# Run the pre-public license, SPDX, proprietary-artifact, and scrub audit gate
./bin/xavier-forall audit-license /path/to/repo --check-history

# Audit all standalone Apache-2.0 repositories in repos.toml
./bin/xavier-forall audit-all

# Verify local nvdriver fork (cargo fmt, clippy -D warnings, gv11b tests, C11 host fixture)
./bin/xavier-forall verify-driver

# Safely fetch remotes across local clones (pass --pull to fast-forward clean repos)
./bin/xavier-forall sync
```
