"""完成所有附件上传后才将草稿发布，作为下次构建判断依据。

与 AX6000 版 publish_release.py 的区别：
- Release 标题与说明写明是 x86_64 通用虚拟机/软路由版，不是 AX6000。
- gh release create 的 --target 不能用官方源码提交号：那个提交属于
  immortalwrt/immortalwrt，在本 fork 里不存在，gh 会失败；
  因此改成 --target codex/build-ax6000（管理分支），源码提交号只写进说明。
- 上传的文件后缀按 x86_64 的镜像类型（.gz / .qcow2 / .vdi / .vmdk / .vhdx / .manifest）。
"""
import os
import subprocess
import sys
from pathlib import Path
from check_release_x86 import api

RELEASE_SUFFIXES = ('.gz', '.qcow2', '.vdi', '.vmdk', '.vhdx', '.manifest')

if __name__ == '__main__':
    repo, tag = os.environ['GITHUB_REPOSITORY'], os.environ['RELEASE_TAG']
    sha = os.environ['SOURCE_SHA']
    output = Path(sys.argv[1])
    notes = output / 'release-notes.md'
    notes.write_text(f'x86_64 通用虚拟机/软路由版 / ImmortalWrt 25.12.2 官方底子 + Passwall2 + OpenClash + MaoFan 默认主题。\n\n官方源码：immortalwrt/immortalwrt 标签 v25.12.2，提交 `{sha}`\n\n配置：`{os.environ["GITHUB_SHA"]}`\n\n镜像：combined.img.gz（BIOS）、combined-efi.img.gz（UEFI）、qcow2（PVE/KVM）、vdi（VirtualBox）、vmdk（VMware）、vhdx（Hyper-V）。\n\n编译成功不代表已经实机/虚拟机测试。不是 AX6000 固件，不要刷到路由器上。\n\n不内置任何个人订阅或固定密码。\n')
    if not api(f'repos/{repo}/releases/tags/{tag}'):
        subprocess.run(['gh', 'release', 'create', tag, '--repo', repo, '--target', 'codex/build-ax6000', '--draft', '--title', f'x86_64 通用虚拟机版 25.12 {tag[-25:]}', '--notes-file', str(notes)], check=True)
    # 构建信息保留在 Artifact 中，Release 只上传固件、包清单及对应校验值。
    assets = [str(p) for p in output.iterdir() if p.is_file() and
              (p.suffix in RELEASE_SUFFIXES or p.name == 'sha256sums')]
    subprocess.run(['gh', 'release', 'upload', tag, '--repo', repo, '--clobber', *assets], check=True)
    subprocess.run(['gh', 'release', 'edit', tag, '--repo', repo, '--draft=false', '--notes-file', str(notes)], check=True)
