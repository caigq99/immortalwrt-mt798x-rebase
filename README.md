# ImmortalWrt - MT798x

## 本 Fork：AX6000 110M 定时构建

### 固件下载列表

仅显示最近一次已成功发布且包含 sysupgrade 镜像的记录，时间为北京时间。编译发布后自动刷新。

<!-- firmware-downloads:start -->

| 发布时间（北京时间） | 固件 | 下载 |
| --- | --- | --- |
| 2026-10-23 05:40:12 | AX6000 110M MTK compact 25.12 | [sysupgrade](https://github.com/saltdion/immortalwrt-mt798x-rebase/releases/download/ax6000-mtk-25.12-03eb30617955-88b0db0057c6/immortalwrt-mediatek-filogic-xiaomi_redmi-router-ax6000-mtkuboot-squashfs-sysupgrade.bin) |

<!-- firmware-downloads:end -->

每周五北京时间 **01:00** 自动同步上游 `25.12`，有尚未成功发布的源码或构建配置时编译厂商无线驱动精简版，并发布 Release。

默认管理分支为 `codex/build-ax6000`；`25.12` 专门用于同步上游。支持手动强制编译及仅检查模式。完整说明见 [自动构建说明](build-config/README.md)。

```
This repository is worked on ImmortalWrt with MTK OpenWrt Feeds patches imported.
```

## Commit Cutoff Revisions

### ImmortalWrt: [ce35a9e](https://github.com/immortalwrt/immortalwrt/commit/ce35a9e4ef1b87fbbc2146036ce6693e4242861a)

```
Merge Official Source

Signed-off-by: Tianling Shen <cnsztl@immortalwrt.org>
```

### MTK OpenWrt Feeds: [08196fa](https://github.com/mediatek/mtk-openwrt-feeds/commit/08196fa6e5d338ce88aa0002f781e2d24289b1f1)

```
[HIGH][openwrt-25][MAC80211][WiFi7][Fix build failure due to license header]

[Description]
Fix image build failure for MP4.3 release SDK.

[Root Cause]
Relevant release patch already includes license header, while internal
commit does not. Hence, duplicate license header is automatically
added when transforming commit to patch, causing patching conflict.

[Solution]
Avoid adding duplicate license header.

[Release-log]
N/A

[How to Verify]
N/A

[Info to Customer]
N/A

Change-Id: Ieb659d0c7763cf11ce2e63cc6bdc53cc2f674000
```

### l1parser: [081bb31](https://github.com/chasey-dev/l1parser/commit/081bb31211efc74594d25bfd1bb5811f3408a205)

```
feat(ucode): add get all device map support
```
## About External Devices HNAT
> [!WARNING]
> Current HNAT support for external devices is basic and lack of complete test for various types. Please use with caution.

> [!IMPORTANT]
> Please keep interface `rxppd` in your bridge device (e.g. `br-lan`) while using external device HNAT.

### Support Matrix:
|               |  Ext as WAN   | Ext as LAN                |
|   :----:      |   :----:      | :----:                    |
|  **Ethernet** |      ✔️       |   ❌                     |
| **AP/ApCli**  |      ✔️       |   ⚠️(**Untested**)       |

## Acknowledgements
HNAT support for external devices is adapted from [Padavanonly's repo](https://github.com/padavanonly/immortalwrt-mt798x-6.6).
