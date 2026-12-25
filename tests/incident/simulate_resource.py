import argparse
import os
import shutil
import subprocess
import sys
import time
from urllib.request import urlopen
from pathlib import Path
from datetime import datetime, timezone

def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def get_memory_info():
    """Return (total_bytes, available_bytes) using Linux /proc/meminfo."""
    values = {}
    try:
        with open("/proc/meminfo", "r", encoding="utf-8") as file:
            for line in file:
                parts = line.split()
                if len(parts) >= 2:
                    key = parts[0].rstrip(":")
                    if key in ("MemTotal", "MemAvailable"):
                        values[key] = int(parts[1]) * 1024
    except OSError as exc:
        raise RuntimeError(f"Không đọc được /proc/meminfo: {exc}") from exc

    if "MemTotal" not in values or "MemAvailable" not in values:
        raise RuntimeError("Không lấy được thông tin RAM từ /proc/meminfo.")

    return values["MemTotal"], values["MemAvailable"]
def simulate_cpu(workers, duration, execute):
    """AS-01: generate CPU load using stress-ng."""
    print("\n[AS-01] Mô phỏng sự cố CPU")
    print("CPU load mục tiêu: 95%")
    print(f"Workers: {workers}")
    print(f"Thời lượng: {duration} giây ({duration / 60:.1f} phút)")
    print("Baseline: Y_CPU=80%, F_CPU=5 phút.")
    stress_ng = shutil.which("stress-ng")
    if not stress_ng:
        print("LỖI: Không tìm thấy stress-ng. Hãy cài stress-ng trên VM trước.")
        return 1

    command = [
        stress_ng,
        "--cpu", str(workers),
        "--cpu-load", "95",
        "--cpu-method", "matrixprod",
        "--timeout", f"{duration}s",
        "--metrics-brief",
    ]
    if not execute:
        print("[DRY-RUN] Chưa tạo tải CPU. Lệnh dự kiến:")
        print(" ".join(command))
        print("Thêm --execute để thực thi.")
        return 0

    print("[AS-01] Bắt đầu tạo tải CPU...")
    print(f"INCIDENT_START_UTC={utc_now()}", flush=True)    
    exit_code = 0

    try:
        subprocess.run(command, check=True)

    except subprocess.CalledProcessError as exc:
        print(f"[ERROR] stress-ng exit code: {exc.returncode}")
        exit_code = exc.returncode or 1

    except KeyboardInterrupt:
        print("\n[INTERRUPTED] Test interrupted.")
        exit_code = 130

    finally:
        print(f"PROCESS_END_UTC={utc_now()}", flush=True)

    if exit_code == 0:
        print("[RESULT] CPU test process completed.")
    else:
        print("[RESULT] CPU test incomplete.")

    return exit_code
def simulate_ram(target_percent, duration, max_available_percent, execute):
    import mmap

    mib = 1024 * 1024
    total, available = get_memory_info()
    usage = 100 * (1 - available / total)

    reserve = max(400 * mib, int(total * 0.12))
    target_available = int(total * (100 - target_percent) / 100)
    required = max(0, available - target_available)
    limit = min(int(available * max_available_percent / 100),
                available - reserve)

    print("[AS-02] RAM load test")
    print(f"Current RAM usage: {usage:.2f}%")
    print(f"Target RAM usage: {target_percent}%")
    print(f"Required allocation: {required // mib} MiB")
    print(f"Allocation limit: {limit // mib} MiB")
    print(f"Safety reserve: {reserve // mib} MiB")
    print(f"Duration: {duration} seconds")

    if target_available < reserve + 32 * mib:
        print("[BLOCKED] Target leaves insufficient RAM reserve.")
        return 1

    if required <= 0 or required > limit:
        print("[BLOCKED] Allocation outside permitted limit.")
        return 1

    if not execute:
        print("[DRY-RUN] No RAM allocated.")
        return 0

    def swap_free():
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("SwapFree:"):
                    return int(line.split()[1]) * 1024
        raise RuntimeError("Cannot read SwapFree")

    initial_swap = swap_free()

    def safety_check():
        _, current = get_memory_info()
        if current < reserve:
            raise RuntimeError("RAM available below safety reserve")
        if initial_swap - swap_free() > 32 * mib:
            raise RuntimeError("Swap usage increased excessively")
        return current

    blocks = []
    allocated = 0
    exit_code = 0

    print(f"INCIDENT_START_UTC={utc_now()}", flush=True)

    try:
        while True:
            current = safety_check()

            if current <= target_available + mmap.PAGESIZE:
                break

            amount = min(32 * mib, current - target_available,
                         limit - allocated)

            amount = amount // mmap.PAGESIZE * mmap.PAGESIZE

            if amount <= 0:
                raise RuntimeError("Allocation limit reached")

            region = mmap.mmap(
                -1, amount,
                flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS
            )
            blocks.append(region)

            for offset in range(0, amount, mmap.PAGESIZE):
                region[offset] = 1

            allocated += amount
            time.sleep(0.25)

        print(f"RAM_ALLOCATED_MIB={allocated // mib}", flush=True)
        print(f"LOAD_READY_UTC={utc_now()}", flush=True)
        print(f"Holding RAM for {duration} seconds...", flush=True)

        end_time = time.monotonic() + duration

        while time.monotonic() < end_time:
            safety_check()
            time.sleep(2)

        print("[RESULT] RAM test process completed.")

    except KeyboardInterrupt:
        print("[INTERRUPTED] Test stopped.")
        exit_code = 130

    except (RuntimeError, OSError, MemoryError) as exc:
        print(f"[STOP] {exc}")
        exit_code = 1

    finally:
        for region in blocks:
            region.close()

        print("RAM RELEASED")
        print(f"RECOVERY_UTC={utc_now()}", flush=True)

    return exit_code

def parse_args():
    parser = argparse.ArgumentParser(
        description="Mô phỏng tải CPU/RAM theo baseline kiểm thử."
    )
    parser.add_argument(
        "--incident",
        choices=("cpu", "ram"),
        required=True,
        help="Chọn kịch bản: cpu (AS-01) hoặc ram (AS-02).",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=480,
        help="Thời lượng chạy tính bằng giây (mặc định: 480).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Số worker CPU cho AS-01 (mặc định: 1).",
    )
    parser.add_argument(
        "--target-percent",
        type=int,
        default=90,
        help="Mức RAM mục tiêu cho AS-02, từ 86 đến 93 (mặc định: 90).",
    )
    parser.add_argument(
        "--max-available-percent",
        type=int,
        default=50,
        help="Tỷ lệ RAM khả dụng tối đa được phép cấp phát, từ 10 đến 95.",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Thực sự chạy mô phỏng. Nếu bỏ qua, script chỉ hiển thị DRY-RUN.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if not sys.platform.startswith("linux"):
        print("LỖI: Script này chỉ hỗ trợ Linux.")
        return 1

    if args.duration <= 0:
        print("LỖI: --duration phải lớn hơn 0.")
        return 1

    if args.workers <= 0:
        print("LỖI: --workers phải lớn hơn 0.")
        return 1

    if not 86 <= args.target_percent <= 93:
        print("LỖI: --target-percent phải nằm trong khoảng 86–93.")
        return 1

    if not 10 <= args.max_available_percent <= 95:
        print("LỖI: --max-available-percent phải nằm trong khoảng 10–95.")
        return 1

    if not args.execute:
        print("Chế độ DRY-RUN: script sẽ không tạo tải thật.")

    if args.incident == "cpu":
        return simulate_cpu(args.workers, args.duration, args.execute)

    return simulate_ram(
        args.target_percent,
        args.duration,
        args.max_available_percent,
        args.execute,
    )


if __name__ == "__main__":
    raise SystemExit(main())
