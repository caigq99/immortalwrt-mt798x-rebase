"""只收集 x86_64 generic 的虚拟机/软路由镜像，避免把其他产物当作发布文件。

镜像名与官方 25.12.2 x86/64 发布一致，例如：
  immortalwrt-25.12.2-x86-64-generic-squashfs-combined.img.gz（BIOS）
  immortalwrt-25.12.2-x86-64-generic-squashfs-combined-efi.img.gz（UEFI）
  immortalwrt-25.12.2-x86-64-generic-squashfs-combined.qcow2 / .vdi / .vmdk / .vhdx
  以及对应的 -efi. 变体。
注意 .qcow2/.vdi/.vmdk/.vhdx 本身不 gzip，只有 .img 有 .gz 版。
"""
import hashlib
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# Release 中实际上传的文件后缀（.img.gz 的后缀是 .gz）。
RELEASE_SUFFIXES = ('.gz', '.qcow2', '.vdi', '.vmdk', '.vhdx', '.manifest')

if __name__ == '__main__':
    root, output = map(Path, sys.argv[1:])
    output.mkdir(exist_ok=True)
    images = root / 'bin/targets/x86/64'
    imgs = sorted(images.glob('*generic-squashfs-combined*.img.gz'))
    assert any(p.name.endswith('combined.img.gz') for p in imgs), '未生成 BIOS combined.img.gz'
    assert any(p.name.endswith('combined-efi.img.gz') for p in imgs), '未生成 UEFI combined-efi.img.gz'
    vms = []
    for suffix in ('.qcow2', '.vdi', '.vmdk', '.vhdx'):
        found = sorted(images.glob(f'*generic-squashfs-combined*{suffix}'))
        assert found, f'未生成 {suffix} 虚拟机镜像'
        vms.extend(found)
    manifests = sorted(images.glob('*generic*.manifest'))
    assert manifests, '未生成软件包清单'
    for path in imgs + vms + manifests:
        shutil.copy2(path, output / path.name)
    now = datetime.now(ZoneInfo('Asia/Shanghai')).isoformat()
    (output / 'build-info.txt').write_text(f'北京时间：{now}\n源码提交：{os.environ["SOURCE_SHA"]}\n配置提交：{os.environ["GITHUB_SHA"]}\n设备：x86_64 generic\n底子：官方 ImmortalWrt 25.12.2（immortalwrt/immortalwrt v25.12.2）\n镜像：combined.img.gz（BIOS）、combined-efi.img.gz（UEFI）、qcow2/vdi/vmdk/vhdx\n')
    # 校验表只引用 Release 中实际上传的镜像与包清单。
    (output / 'sha256sums').write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in sorted(output.iterdir()) if p.is_file() and p.suffix in RELEASE_SUFFIXES))
