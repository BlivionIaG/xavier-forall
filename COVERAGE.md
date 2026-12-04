# Ecosystem Feature, Implementation & Coverage Matrix

Single-place index of what works on live **NVIDIA Jetson AGX Xavier (`Tegra194` / `GV11B sm_72`)** silicon today, what has known caveats or active defects, and what still needs implementation across all repositories in `repos.toml`.

> **Validation scope:** All hardware measurements come from single-board AGX Xavier (`32 GiB` unified LPDDR4x) verification in default `MODE_15W_DESKTOP` unless noted otherwise. Multi-board checks (e.g., cross-node NCCL) remain unverified.

---

## 1. Repository Overview

| Repository | Role | Branch | Status Summary |
|---|---|---|---|
| `BlivionIaG/xavier-forall` | Meta-manifest, sync/PR CLI, license audit & coverage tracker | `main` | Active (`audit-all`, `verify-driver`, `pr-status`) |
| `BlivionIaG/xavier-dev` | Monorepo workbench, kernel patches, PKGBUILDs, test suites | `main` | Public (`412`-commit scrubbed history; `169`-row feature baseline) |
| `BlivionIaG/xavier-os` | Scrubbed reproducible Arch Linux ARM distribution recipes | `main` | Public release `v0.2.5`; unsigned local repo (Gate B open) |
| `BlivionIaG/volta-forever` | CUDA `13.0.2` toolchain + `bf16tc` + ABI bridge on CUDA `12.6` | `feat/aarch64-xavier-sm72` | Live-verified (`llama.cpp`, `cuda-extended` `27/0`) |
| `BlivionIaG/nvdriver` | Open Rust ARM64 PCIe + internal `GV11B` Linux `7.3` driver | `feat/arm64-xavier-gv11b` | Live-verified Stages `0..5` (PMU HS ACR + FECS/GPCCS + GR) + DRM |
| `BlivionIaG/TensorFold` | Volta `sm_72` inference engine & Vulkan compute | `feat/xavier-sm72-lfm3-omni` | Live-verified Vulkan stages `1..5` & `sm_72` compute |
| `BlivionIaG/xavier-nvml` | Clean-room `libnvidia-ml.so.1` & `nvidia-smi` (`0 MiB` CMA) | `main` | Extracted, audited (`0` findings), live-verified |
| `BlivionIaG/xcufile` | Clean-room synchronous GPUDirect Storage client (`nvidia-fs`) | `main` | Extracted, audited (`0` findings), live-verified on `64 KiB` L5 |
| `BlivionIaG/xavier-tools` | V4L2 M2M video CLI + mainline power/fan/EMC stack | `main` | Extracted, audited (`0` findings), live-verified |
| `BlivionIaG/xavier-lite` | PagedAttention-lite W4A16 LLM server (`sm_72` kernels) | `main` | Extracted, audited (`0` findings), live-verified |

---

## 2. System, Kernel & Platform Coverage

| Feature | State | Verified Baseline & Evidence |
|---|---|---|
| Default boot & UEFI safety | **Done** | Unattended NVMe boot into `arch-mainline-L4`; cold boot without rescue USB; `nvbootctrl` retry-counter guard (`RETRY_COUNT_A=3`) |
| Mainline Linux `7.3.6` (`4 KiB` + DLA) | **Done** | Default `7.3.6-xavier1-gpu` (`tegra194-p2972-0000-dla.dtb`); OOT `host1x`/`nvmap`/`nvgpu`/`nvdla`/`tegra-drm`; native DT MAC; CMA `DESTROY_DUMB` fix; `MODULE_SIG_FORCE=y` |
| LTS rollback kernel (`6.18.63`) | **Done** | `6.18.63-xavier3-gpu` kept as `arch-mainline-L4-prev` rollback; stock `5.10.216-tegra` (`primary` / `arch-usb`) kept as serial fallback |
| `64 KiB` GDS kernel (`7.3.6` L5) | **Done** | Opt-in `7.3.6-xavier4k-gpu` + `nvidia-fs` `2.31.5`; `0.80 GiB/s` `xcufile`, `100` cycles leak-free |
| Desktop (`Omarchy` / `Hyprland`) | **Caveat** | Default packaged session renders on CPU `llvmpipe` (`1080p60`); opt-in `omarchy-gpu` runs Hyprland + sandboxed Chromium ANGLE on `GV11B`, while X11 GLX stays `llvmpipe` and `wp_linux_drm_syncobj` hangs |
| Display (`HDMI`) | **Caveat** | EDID `1080p60` & `4K30` clean; `4K60` has SCDC channel-1 errors (marginal link); live cable hotplug unexercised |
| Hardware Video (`NVDEC`/`NVENC`/`VIC`) | **Done** | Isolated R36 V4L2 M2M + `xavier-nvcodec`/`xavier-video` (`H.264`/`HEVC`/`VP9` transcodes, `0 KiB` CMA delta) + DeepStream `7.0` (`134.51 FPS`) |
| Power / Thermal / EMC (`xavier-tools`) | **Done** | `xavier-power` (`eco`/`15w-stock`/`15w-perf`), `xavier-fancontrol` (`82 C` failsafe), `xavier-smi` INA3221 rails, opt-in `xavier-powerd` (`1331.2 <-> 665.6 MHz` dynamic EMC) |
| Containers & Firewall | **Caveat** | Docker `29.x` & Podman `6.2.1` rootless/rootful bridge NAT + full GPU/NVML/`nvidia-smi`/`1331 MHz` EMC CDI parity; `ufw` active across reboots (`ufw-docker` RFC1918 default trust) |
| Audio & USB Input | **Caveat** | HDMI audio confirmed audible; analog/mic untested; wireless receiver works in GPU session, wired/lock-screen/software-session typing untested |
| Kernel & Distro Hygiene | **Caveat** | `Nautilus` terminal-cwd helper lacks `CONFIG_PROC_CHILDREN`; `kernel lockdown=integrity` blocked by `/dev/mem` `nvbootctrl` dependency; `xavier-os` repo unsigned (Gate B open) |

---

## 3. Compute, CUDA, Frameworks & Serving Coverage

| Component | State | Details |
|---|---|---|
| Pure CUDA `12.6.85` host stack | **Done** | Clean login `$PATH`; `pacman -Qkk` `0` altered files; cuBLAS `12.6.1.4`, cuDNN `9.10.2`, cuFFT, cuRAND, cuSPARSE, cuSOLVER, NVRTC, VMM POSIX-fd sharing |
| CUDA `13.0.2` via `volta-forever` | **Done** | Opt-in `xavier-cuda-select` toggle (`12.6` default); `xavier-nvcc-13` `sm_72`/`c++14` rewrite; `bf16tc` software BF16 Tensor Core shim (`0.731 TFLOPS` `cublasLt`); `cuda-extended` `27/0/2w/2s` (`0` fails) |
| `llama.cpp` (`aa75ff323`, `FORCE_CUBLAS=ON`) | **Done** | CUDA `13.0` + `VF_CAPABILITY=7.5`: `Llama-3.2-3B` `357.24` pp / `17.65` tg tok/s, `Qwen3.8-27B` `23.45` pp / `2.68` tg tok/s (`12.6` parity) |
| `xavier-nvml` (`12.540.5.0`) | **Done** | Sysfs/procfs/hwmon/debugfs clean-room `libnvidia-ml.so.1` + `nvidia-smi`; `0 MiB` CMA, `0` FD leak across `500–1000` calls; Python/PyTorch/Docker/Podman CDI verified |
| `xcufile` (GPUDirect Storage) | **Done** | Clean-room synchronous `cuFile*` client over `/dev/nvidia-fs*` (`64 KiB` L5 kernel); host-pinned/managed buffers only (NVIDIA `libcufile` unsupported on Xavier) |
| `xavier-lite` (`sm_72` W4A16 server) | **Done** | Native `sm_72` AWQ GEMM (`19.03x` vs PyTorch baseline) + paged GQA FlashAttention (`0.000000` max diff); `146` non-HTTP + `37` HTTP + live `uvicorn` CUDA tests pass |
| ONNX Runtime `1.22.0` (`CUDA` + `cuDNN`) | **Caveat** | Built from Software Heritage source; `639/719` ORT test models place cleanly on CUDA EP + CPython `3.14` wheel; custom INT8 `DequantizeLinear`/`QLinearMatMul`; `uint16` QDQ & dynamic-shape subgraphs use CPU |
| PyTorch `2.14.1` (`sm_72` + FA int4) | **Caveat** | Private `sm_72` wheel + GQA/MQA FlashAttention passes `84` GPU integration checks (`cuda-graph` warning); clean reproducible from-scratch rebuild & `pip check` dependency closure still open |
| OpenCV `4.11.0` (`CUDA`) | **Done** | `sm_72` contrib CUDA build (`resize` LINEAR/CUBIC downscale fix) |
| Vulkan `1.3.251` Compute & `TensorFold` | **Done** | Isolated R36 ICD (`/opt/xavier-vulkan/r36`); `vulkaninfo --summary` + `TensorFold` `-Dvulkan=true` stages `1..5` pass |
| Unified / Managed Memory | **Caveat** | Zero-copy works (`concurrentManagedAccess=0`); `cudaMemPrefetchAsync` & `PreferredLocation` fail with error `101` |
| NVIDIA DLA (`Core 0/1`) & TensorRT | **Caveat** | `/dev/nvhost-ctrl-nvdla{0,1}` probe cleanly (`cudlaDeviceGetCount=2`); JetPack 5 TensorRT `8.5.2` runs engines with deserialize warnings; TensorRT `10.3`/`10.4` fail `createBuilderConfig` on T194 SRAM; `TensorRT-LLM` **Blocked** (`sm_80+` ISA) |
| `vLLM` | **Broken** | `vllm-main` hits `ptxas` `.target sm_75` (`tanh`); `v0.8.5` blocked by Python/Torch pins (`xavier-lite` replaces it) |

---

## 4. Open-Source Rust GPU Driver (`nvdriver`) Coverage

### 4.1 Internal `GV11B` Native `nvidia_rs.ko` Bring-Up Ladder (`BlivionIaG/nvdriver@feat/arm64-xavier-gv11b`)

| Stage | Scope | Host Tests | Live Xavier Silicon (`7.3.6-xavier1-gpu`) |
|---|---|---|---|
| **0** | Platform probe (`nvidia,gv11b`), BPMP clocks/reset, 40-bit DMA, IRQ wiring, `rmapi_node`, `hwmon`, `nvidia_rs_drm.ko` | Pass | **Live-Verified** (`boot0=0x15b000a1`, `boot42=0x15ba1000`, `dma=40-bit`, `irq=217`, `hwmon` 15W/95C/105C, `/dev/dri/renderD129`) |
| **1** | 10-blob `/lib/firmware/gv11b/` loader & validator (`gv11b_fw`), 4 KiB sysmem BAR2 instance block, platform IRQ handler | Pass | **Live-Verified** (`fw=1`, `4096 B` coherent instance block, platform IRQs registered) |
| **2** | Sysmem BAR2 bind (`PBUS_BAR2_BLOCK` `0xe01894d4`) + readback verification | Pass | **Live-Verified** (`bar2=0xe01894d4`, clean bind & quiesce) |
| **3** | Privring enumerate, FB sysmem init (`0x100c80`), PDB TLB invalidate, fuse probe, `FB_MMU_WPR_INFO` WPR1 discovery | Pass | **Live-Verified** (`fb=1`, `priv=1`, `dbg=0`, real `2 MiB` WPR1 discovered) |
| **4** | `PMC_ENABLE` PFIFO/PGRAPH release, `compose_wpr_blob` (`[GPCCS, FECS]` on `NETD_img.bin`), `patch_acr_desc_v1` (`wpr_region_id=0`), PMU HS ACR boot | Pass | **Live-Verified** (`PMU HS ACR OK`: `blob_sz=49408`, `mb0=0`, `mb1=0`, `bar0_err=0`, `ecc=0`, `acr=1`) |
| **5** | GR/FECS/GPCCS ctxsw start, discover methods (`image_size`), GV11B GR deltas, SM ECC fuse & status readback | Pass | **Live-Verified** (`gr=1`, `img_sz=228608`, `ecc=0`, clean unload with `0` oops) |
| **6+** | Native `nvidia_rs.ko` FIFO/runlist/channel, `GV11B` MMU VMM map/unmap, TSG/USERD doorbell & direct compute ioctls without `nvgpu` | Core unit tests (`gv11b_sysmem_userd`, `rmapi`) | **Needs Implementation** in `platform_driver.c` / RM glue |

### 4.2 Live Userspace Bridge (`gv11b_bridge` over `/dev/nvgpu/igpu0/*` + `/dev/nvmap`)

- **Live-Verified (8 Gates + Real-World LLM/VLM, zero `libcuda.so.1`):** `nv_rs_core` chip detection (`0x15b`), `gv11b_fw` validation, `VOLTA_DMA_COPY_A` (`0xc3b5`, `40.54 GB/s` streaming BW with `0x805` CE coherence), custom `sm_72` CUBIN execution (`axpy`, `0.474 TFLOPS` double-buffered `64x64` WMMA GEMM, SwiGLU MLP, 3-kernel Multi-Head Causal Self-Attention with `0.000000` max diff), `USERMODE_SUBMIT` (`75,140 launches/s`, `10.7 us` median), `nv_rs_core::rmapi` `CLASS_SYSTEM` USERD + `CMD_SCHEDULE` (`NvStatus::OK`), `NVC3C0_SET_SKEDCHECK (0x023c=1)` unlocking `> 48 KiB` SMEM (`98,304 B`), `0` FD / `0 KiB` CMA leaks, and `25w-perf` 3-way `TensorFold` parity (`75/75` runs, `100%` bit-exact SHA match vs Stock CUDA 12.6 & `volta-forever`, `<= 45.0 °C`: `Inkling-2-Mini-HI2-3.5bpw` `18.53` tok/s DSpark, `LFM3-1.7B` W8A8 `62.1` tok/s DSpark / `331 ms` 36K KV cache TTFT, `LFM3-Omni-2B` vision `503.0` tok/s `vis256` & `44.2` tok/s DSpark).

### 4.3 Upstream `nvdriver/nvdriver` PR Stack (Branch Sync Status)

- **Merged (10 PRs):** `#224` (ARM64/PAC/LP64), `#355` (`GV11B` arch/MMU/`gv11b_fw`), `#356` (`GV11B` RMAPI/USERD), `#437` (pre-GSP bring-up plan), `#438` (`sm_72` GR params/identity/CE caps), `#440` (Volta 3D/2D classes), `#443` (10W–30W caps), `#444` (bus-agnostic hwmon), `#452` (no discrete NVDEC/NVENC on `GV11B`), `#467` (GPCCLK OPP table & hwmon policy).
- **Open & Mergeable Ready PRs (7 PRs, rebased on `master` `5879d3b3`, `0` unresolved review threads):** `#385`, `#434`, `#439`, `#441`, `#468`, `#469`, `#470`.
- **Open Draft PRs (2 PRs):** `#435` (depends on `#385` + `#434`), `#455` (`MERGEABLE`, bring-up docs & parity matrix; held until `#385`/`#434`/`#435`/`#441` land).

---

## 5. Actionable Backlog

### Done / Live-Verified
- Mainline `7.3.6-xavier1-gpu` default desktop boot, `6.18.63-xavier3-gpu` LTS rollback, and `7.3.6-xavier4k-gpu` (`64 KiB` GDS) label.
- Pure CUDA `12.6.85` stack + opt-in CUDA `13.0.2` (`volta-forever` `bf16tc` + ABI translation) + `llama.cpp` prefill/decode parity.
- Native clean-room `xavier-nvml` (`0 MiB` CMA), `xcufile` GDS (`nvidia-fs`), `xavier-tools` (`NVENC`/`NVDEC`/`VIC` + power/fan/EMC), and `xavier-lite` (`sm_72` W4A16 server).
- Four standalone Apache-2.0 repositories published publicly with clean git histories passing `audit-license --check-history` (`0` findings).
- `nvdriver` Stages `0..5` (`nvidia_rs.ko` + `nvidia_rs_drm.ko`) live-verified on Xavier silicon (`PMU HS ACR OK` with `mb0=0`, `gr=1`, `img_sz=228608`, `ecc=0`), plus 8-gate + 3-way `Inkling-2`/`LFM3` W8A8 zero-`libcuda.so.1` runner (`75/75` bit-exact runs) and `7` ready upstream PRs cleanly rebased on `nvdriver/nvdriver@5879d3b3`.

### Needs Fix / Known Caveats
1. **12-hour Continuous Stability Soak:** Earlier 12 h run ended early (`INCOMPLETE`); complete an uninterrupted 12 h soak + idle/load/DRM validation run.
2. **Display & Session Polish:** `4K60` HDMI link signal integrity (SCDC errors), HDMI default audio sink auto-selection across cold TV-off boots, wired keyboard/lock-screen/SDDM text-entry verification, `foot` / `Xwayland` / explicit-sync caveats in opt-in `omarchy-gpu`.
3. **Python & AI Packaging:** Clean reproducible from-scratch PyTorch `sm_72` wheel rebuild with `pip check` dependency closure; CUDA managed-memory semantics (`concurrentManagedAccess`); ONNX Runtime `uint16` QDQ / shape-subgraph gaps; TensorRT `10.x` T194 incompatibility.
4. **Security & Kernel Minor Fixes:** Enable `CONFIG_PROC_CHILDREN=y` for Nautilus terminal-cwd helper; audit legacy account credential rotation on hardware targets cleanly without tracking secrets.

### Needs Implementation (Next Milestones)
1. **`nvdriver` Native Compute Without `nvgpu` (Stages `6..9`):** Wire `nvidia_rs.ko` IOMMU/sysmem VMM allocation, channel/TSG/runlist creation, `USERD` doorbell mapping, and GR context-switch inside kernel C/Rust glue so `gv11b_bridge`-style compute runs purely on `nvidia_rs.ko` (`nvgpu` unloaded).
2. **Upstream `nvdriver/nvdriver` Promotion:** Merge/land ready stack (`#385`, `#434`, `#439`, `#441`, `#468`, `#469`, `#470`), then rebase and promote `#435` and `#455` (`docs/GPU_BRINGUP_GUIDE.md` Stage-3c updates).
3. **`xavier-os` Gate B Signing & Stale eMMC Cleanup:** Sign `[xavier-os]` Arch package repository cleanly and verify two independent identical mainline kernel builds; retire stale eMMC backup partition after retention verification.
4. **Multi-Board Validation (Hardware-Dependent):** Cross-board NCCL all-reduce and clean-install verification once a second AGX Xavier unit is available.
