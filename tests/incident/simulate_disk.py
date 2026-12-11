#!/usr/bin/env python3
"""AS-03 Disk theo baseline.md: chỉ dùng filesystem thử nghiệm riêng /mnt/testfs."""

import argparse
import os
import shutil
import sys
import time
from pathlib import Path

EXPECTED_MOUNT = "/mnt/testfs"
WARNING_THRESHOLD = 85
F_DISK_SECONDS = 120
DEFAULT_DURATION = F_DISK_SECONDS + 180  # 2 phút F_DISK + 3 phút dự phòng


def get_mount_source(mountpoint):
    """Lấy source filesystem đang mount tại mountpoint từ /proc/mounts."""
    target = os.path.realpath(mountpoint)
    with open("/proc/mounts", "r", encoding="utf-8") as mounts:
        for line in mounts:
            fields = line.split()
            if len(fields) >= 2 and os.path.realpath(fields[1]) == target:
                return fields[0]
    return None


def simulate_disk(directory, duration):
    directory = os.path.realpath(directory)

    if directory != os.path.realpath(EXPECTED_MOUNT):
        raise RuntimeError(
            f"Chỉ cho phép chạy trên filesystem thử nghiệm {EXPECTED_MOUNT}; "
            "không chạy trên / hoặc thư mục dữ liệu thật."
        )

    source = get_mount_source(directory)
    if not source or not source.startswith("/dev/loop"):
        raise RuntimeError(
            f"{directory} không được xác nhận là loop device riêng "
            f"(source hiện tại: {source}). Hãy kiểm tra mount trước khi chạy."
        )

    usage = shutil.disk_usage(directory)
    total = usage.total
    used = total - usage.free
    target_used = int(total * WARNING_THRESHOLD / 100)
    required_bytes = max(0, target_used - used)

    # Không dùng hết phần trống; cần có khoảng dự phòng tối thiểu 10%.
    safe_max = int(usage.free * 0.90)
    allocation = min(required_bytes, safe_max)

    print("[AS-03] Disk test trên filesystem riêng.")
    print(f"Mountpoint: {directory}")
    print(f"Filesystem source: {source}")
    print(f"Filesystem size: {total // (1024 * 1024)} MB")
    print(f"Usage hiện tại: {used * 100 / total:.1f}%")
    print(f"Ngưỡng Baseline Y_DISK: {WARNING_THRESHOLD}%")
    print(f"F_DISK: {F_DISK_SECONDS} giây")
    print(f"Thời gian giữ file: {duration} giây")
    print(f"Dung lượng dự kiến cấp phát: {allocation // (1024 * 1024)} MB")

    if required_bytes <= 0:
        print("[AS-03] Filesystem đã đạt/vượt ngưỡng 85%; không tạo thêm file.")
        return
    if allocation < required_bytes:
        raise RuntimeError(
            "Không đủ dung lượng an toàn để đạt 85% mà vẫn giữ 10% dự phòng. "
            "Không tạo file."
        )
    if allocation <= 0:
        raise RuntimeError("Không có dung lượng phù hợp để tạo file kiểm thử.")

    file_path = Path(directory) / "as03_disk_test.tmp"
    if file_path.exists():
        raise RuntimeError(f"File {file_path} đã tồn tại; hãy kiểm tra trước.")

    fd = None
    try:
        flags = os.O_CREAT | os.O_EXCL | os.O_RDWR
        fd = os.open(file_path, flags, 0o600)
        os.posix_fallocate(fd, 0, allocation)
        os.close(fd)
        fd = None

        current = shutil.disk_usage(directory)
        print(f"[AS-03] Đã tạo file: {file_path}")
        print(f"[AS-03] Usage sau cấp phát: {(current.total-current.free)*100/current.total:.1f}%")
        print(f"[AS-03] Giữ trạng thái trong {duration} giây...")
        time.sleep(duration)
    finally:
        if fd is not None:
            os.close(fd)
        if file_path.exists():
            file_path.unlink()