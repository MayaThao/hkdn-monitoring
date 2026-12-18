import argparse
import os
import shutil
import subprocess
import sys
import time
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
        "--timeout", f"{duration}s",
        "--metrics-brief",
    ]

    if not execute:
        print("[DRY-RUN] Chưa tạo tải CPU. Lệnh dự kiến:")
        print(" ".join(command))
        print("Thêm --execute để thực thi.")
        return 0

    print("[AS-01] Bắt đầu tạo tải CPU...")
    try:
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError as exc:
        print(f"[AS-01] stress-ng kết thúc với mã lỗi {exc.returncode}.")
        return exc.returncode or 1
    except KeyboardInterrupt:
        print("\n[AS-01] Đã nhận yêu cầu dừng từ người dùng.")
        return 130

    print("[AS-01] Hoàn tất tạo tải CPU.")
    return 0


def simulate_ram(target_percent, duration, max_available_percent, execute):
    """AS-02: allocate and hold RAM while respecting an available-memory cap."""
    print("\n[AS-02] Mô phỏng sự cố RAM")

    try:
        total, available = get_memory_info()
    except RuntimeError as exc:
        print(f"LỖI: {exc}")
        return 1

    current_used = total - available
    target_used = int(total * target_percent / 100)
    required_bytes = max(0, target_used - current_used)

    # Limit allocation to a portion of currently available RAM to reduce OOM risk.
    safe_limit = int(available * max_available_percent / 100)
    allocation = min(required_bytes, safe_limit)

    mb = 1024 * 1024
    current_percent = current_used * 100 / total
    planned_percent = (current_used + allocation) * 100 / total

    print(f"Tổng RAM: {total // mb} MB")
    print(f"RAM khả dụng: {available // mb} MB")
    print(f"Mức sử dụng hiện tại: {current_percent:.1f}%")
    print(f"Mục tiêu cấu hình: {target_percent}% (Baseline Y_RAM=85%)")
    print(f"Dự kiến cấp phát: {allocation // mb} MB")
    print(f"Mức sử dụng dự kiến: khoảng {planned_percent:.1f}%")
    print(f"Giới hạn cấp phát: {max_available_percent}% RAM khả dụng")
    print(f"Thời lượng giữ RAM: {duration} giây (Baseline F_RAM=5 phút)")

    if allocation <= 0:
        print("[AS-02] Không cần cấp phát thêm RAM.")
        return 0
    if allocation < required_bytes:
        print(
            "[CẢNH BÁO] Giới hạn an toàn khiến mức RAM có thể không đạt "
            "mục tiêu cấu hình."
        )

    if not execute:
        print("[DRY-RUN] Chưa cấp phát RAM. Thêm --execute để thực thi.")
        return 0

    print("[AS-02] Bắt đầu cấp phát RAM...")
    memory_block = None

    try:
        # Allocate once, then touch one byte per page so the OS commits the pages.
        memory_block = bytearray(allocation)
        page_size = os.sysconf("SC_PAGE_SIZE")
        for offset in range(0, allocation, page_size):
            memory_block[offset] = 1

        print("[AS-02] Đã cấp phát RAM. Đang giữ bộ nhớ theo thời lượng...")
        time.sleep(duration)

    except MemoryError:
        print("[AS-02] Không đủ bộ nhớ để cấp phát; dừng bài test an toàn.")
        return 1
    except KeyboardInterrupt:
        print("\n[AS-02] Đã nhận yêu cầu dừng từ người dùng.")
        return 130
    finally:
        if memory_block is not None:
            del memory_block
            print("[AS-02] Đã giải phóng vùng RAM mô phỏng.")

    print("[AS-02] Hoàn tất mô phỏng RAM.")
    return 0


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
        help="Tỷ lệ RAM khả dụng tối đa được phép cấp phát, từ 10 đến 50.",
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

    if not 10 <= args.max_available_percent <= 50:
        print("LỖI: --max-available-percent phải nằm trong khoảng 10–50.")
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
