"""合并 x86-64 精简配置，收敛为单设备 generic；校验目标、插件与虚拟机镜像选项。

与 AX6000 版 prepare_config.py 的区别：
- 不读上游 defconfig/mt7986-ax6000.config（x86_64 没有按设备的 defconfig，
  标准做法是只写目标选项再 make defconfig 由构建系统补全默认值），
  因此合并底子为空配置，只写 x86-64.config 里的条目。
- 不校验 110M DTS 分区、不校验 mt_wifi / warp / hnat 等 mediatek 厂商驱动。
- --verify 额外检查虚拟机镜像选项（GRUB / EFI / GZIP / QCOW2 / VDI / VMDK / VHDX）
  与 squashfs 根文件系统。
- --verify-kernel 的内核配置路径是 x86_64 的
  build_dir/target-*/linux-x86_64/linux-*/.config。
"""
import re
import sys
from pathlib import Path

TARGET = 'CONFIG_TARGET_x86_64_DEVICE_generic'


def parse(text):
    result = {}
    for line in text.splitlines():
        match = re.fullmatch(r'(CONFIG_\w[\w-]*)=(.*)', line)
        unset = re.fullmatch(r'# (CONFIG_\w[\w-]*) is not set', line)
        if match:
            result[match[1]] = match[2]
        elif unset:
            result[unset[1]] = 'n'
    return result


def verify(root):
    config = parse((root / '.config').read_text())
    for key in ['CONFIG_TARGET_x86', 'CONFIG_TARGET_x86_64', TARGET,
                'CONFIG_TARGET_ROOTFS_SQUASHFS',
                'CONFIG_GRUB_IMAGES', 'CONFIG_GRUB_EFI_IMAGES',
                'CONFIG_TARGET_IMAGES_GZIP',
                'CONFIG_QCOW2_IMAGES', 'CONFIG_VDI_IMAGES',
                'CONFIG_VMDK_IMAGES', 'CONFIG_VHDX_IMAGES',
                # 用户自选：Passwall2 + OpenClash + MaoFan 必须编进去，
                # 任一缺失说明 feed 或本地包没接上，尽早失败而不是发一个缺插件的固件。
                'CONFIG_PACKAGE_luci-app-passwall2', 'CONFIG_PACKAGE_luci-app-openclash',
                'CONFIG_PACKAGE_luci-theme-maofan', 'CONFIG_PACKAGE_luci-app-maofan',
                'CONFIG_PACKAGE_maofan-data', 'CONFIG_PACKAGE_maofan-stun',
                'CONFIG_PACKAGE_nlbwmon']:
        assert config.get(key) == 'y', f'必要配置未生效：{key}'
    for key in ['CONFIG_TARGET_MULTI_PROFILE',
                # mediatek / AX6000 闭源驱动专属，x86_64 版绝不能出现。
                'CONFIG_TARGET_mediatek', 'CONFIG_TARGET_mediatek_filogic',
                'CONFIG_PACKAGE_kmod-mt_wifi', 'CONFIG_PACKAGE_kmod-mt7915e',
                'CONFIG_PACKAGE_kmod-warp', 'CONFIG_PACKAGE_kmod-mediatek_hnat',
                'CONFIG_PACKAGE_luci-app-mtwifi-cfg', 'CONFIG_PACKAGE_luci-app-turboacc-mtk',
                'CONFIG_PACKAGE_luci-app-passwall',
                'CONFIG_PACKAGE_luci-app-daed']:
        assert config.get(key, 'n') == 'n', f'意外启用：{key}'
    print('单设备 x86_64 generic、插件清单及虚拟机镜像选项检查通过')


def verify_kernel(root):
    # 顶层 CONFIG_KERNEL_* 与 Linux 的 CONFIG_* 不是一一对应；检查最终内核配置。
    paths = list((root / 'build_dir').glob('target-*/linux-x86_64/linux-*/.config'))
    assert len(paths) == 1, f'预期一个已生成的内核配置，实际找到 {len(paths)} 个'
    config = parse(paths[0].read_text())
    for key in ['CONFIG_BPF', 'CONFIG_BPF_SYSCALL', 'CONFIG_BPF_JIT',
                'CONFIG_CGROUP_BPF', 'CONFIG_BPF_STREAM_PARSER',
                'CONFIG_BPF_EVENTS', 'CONFIG_DEBUG_INFO_BTF', 'CONFIG_XDP_SOCKETS']:
        assert config.get(key) == 'y', f'实际内核缺少必要功能：{key}'
    for key in ['CONFIG_NET_CLS_BPF', 'CONFIG_NET_ACT_BPF', 'CONFIG_XDP_SOCKETS_DIAG']:
        assert config.get(key) in ('y', 'm'), f'实际内核缺少必要模块：{key}'
    print('实际 Linux 内核 BPF/BTF/XDP 配置检查通过')


if __name__ == '__main__':
    if sys.argv[1] == '--verify-kernel':
        verify_kernel(Path(sys.argv[2]))
    elif sys.argv[1] == '--verify':
        verify(Path(sys.argv[2]))
    else:
        root = Path(sys.argv[1])
        # x86_64 没有按设备的 defconfig 文件：以空配置为底，只合入 x86-64.config，
        # 随后 workflow 里跑 make defconfig 由构建系统补全其余默认值。
        config = parse(Path(sys.argv[2]).read_text())
        for key in list(config):
            if key.startswith('CONFIG_TARGET_DEVICE_') or (key.startswith('CONFIG_TARGET_') and '_DEVICE_' in key):
                del config[key]
        config.update({TARGET: 'y', 'CONFIG_TARGET_MULTI_PROFILE': 'n',
                       'CONFIG_TARGET_PER_DEVICE_ROOTFS': 'n',
                       'CONFIG_TARGET_x86': 'y', 'CONFIG_TARGET_x86_64': 'y'})
        (root / '.config').write_text(''.join(f'# {key} is not set\n' if value == 'n' else f'{key}={value}\n' for key, value in config.items()))
