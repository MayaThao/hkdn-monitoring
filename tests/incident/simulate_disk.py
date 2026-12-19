#!/usr/bin/env python3
"""AS-03 Disk: chỉ dùng filesystem thử nghiệm riêng /mnt/testfs."""
import argparse, os, shutil, sys, time
from pathlib import Path

EXPECTED_MOUNT = "/mnt/testfs"
WARNING_THRESHOLD = 85
TARGET_PERCENT = 88
F_DISK_SECONDS = 120
DEFAULT_DURATION = F_DISK_SECONDS + 180


def get_mount_source(mountpoint):
    target = os.path.realpath(mountpoint)
    source = None
    with open("/proc/mounts", "r", encoding="utf-8") as mounts:
        for line in mounts:
            f = line.split()
            if len(f) >= 2 and os.path.realpath(f[1]) == target:
                source = f[0]   # lấy mount cuối cùng (đang nằm trên cùng)
    return source


def simulate_disk(directory, duration):
    directory = os.path.realpath(directory)
    if directory != os.path.realpath(EXPECTED_MOUNT):
        raise RuntimeError(f"Chỉ cho phép chạy trên {EXPECTED_MOUNT}.")
    source = get_mount_source(directory)
    if not source or not source.startswith("/dev/loop"):
        raise RuntimeError(f"{directory} không phải loop device riêng (source: {source}).")

    usage = shutil.disk_usage(directory)
    total = usage.total
    used = total - usage.free
    required = max(0, int(total * TARGET_PERCENT / 100) - used)
    allocation = min(required, int(usage.free * 0.90))

    print("[AS-03] Disk test trên filesystem riêng.")
    print(f"Mountpoint: {directory} ({source})")
    print(f"Usage hiện tại: {used * 100 / total:.1f}%")
    print(f"Ngưỡng Warning: >{WARNING_THRESHOLD}%, mục tiêu: {TARGET_PERCENT}%")
    print(f"Dung lượng sẽ cấp phát: {allocation // (1024 * 1024)} MB")

    if required <= 0:
        print("Đã đạt mục tiêu, không tạo thêm file.")
        return
    if allocation < required:
        raise RuntimeError("Không đủ dung lượng an toàn. Không tạo file.")

    file_path = Path(directory) / "as03_disk_test.tmp"
    if file_path.exists():
        raise RuntimeError(f"File {file_path} đã tồn tại; hãy kiểm tra trước.")

    fd = None
    try:
        fd = os.open(file_path, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600)
        os.posix_fallocate(fd, 0, allocation)
        os.close(fd)
        fd = None
        cur = shutil.disk_usage(directory)
        print(f"[AS-03] Usage sau cấp phát: {(cur.total - cur.free) * 100 / cur.total:.1f}%")
        print(f"[AS-03] Giữ trạng thái trong {duration} giây...")
        time.sleep(duration)
    finally:
        if fd is not None:
            os.close(fd)
        if file_path.exists():
            file_path.unlink()


def main():
    p = argparse.ArgumentParser(description="AS-03 Disk test")
    p.add_argument("--directory", default=EXPECTED_MOUNT)
    p.add_argument("--duration", type=int, default=DEFAULT_DURATION)
    p.add_argument("--execute", action="store_true", help="Thực sự tạo file; bỏ qua = DRY-RUN")
    a = p.parse_args()

    if not a.execute:
        u = shutil.disk_usage(a.directory)
        print("Chế độ DRY-RUN: không tạo file.")
        print(f"Usage hiện tại: {(u.total - u.free) * 100 / u.total:.1f}%")
        return 0

    print(time.strftime("INCIDENT_START_UTC=%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    try:
        simulate_disk(a.directory, a.duration)
    except RuntimeError as e:
        print(f"[LỖI] {e}")
        return 1
    print(time.strftime("RECOVERY_UTC=%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
