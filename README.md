![AssistKeep · 长按电源键，唤起你选的助理](docs/images/assistkeep.svg)

简体中文 · [English](docs/English.md)

在部分 Android 手机上，即使已将 ChatGPT 设为默认数字助理，长按电源键仍会唤醒手机自带的助手。有时这个问题在锁屏再解锁后才会出现。

**AssistKeep** 可以检查并调整电源键的快捷方式和系统使用的语音服务。设置完成后，长按电源键即可唤醒你在系统中选择的数字助理。整个过程无需 Root 权限。

支持荣耀、小米、Redmi、POCO、OPPO、vivo 和 iQOO。具体可用的功能取决于机型和系统版本，详见[兼容性说明](docs/Compatibility.md)。

## 下载

**首次调整电源键需要使用电脑。** 只安装手机应用不会改变长按电源键的功能。

| 文件 | 用途 |
| --- | --- |
| [电脑工具和源码（ZIP）](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.zip) | 检查、调整和恢复电源键设置。解压后即可使用，无需编译。 |
| [手机应用（APK）](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.apk) | 查看设置、更换助理，适用于 Android 13 及以上版本。使用 OPPO 辅助程序时需要安装。 |

## 设置长按电源键

### 1. 选择默认数字助理

在手机的「设置」里搜索「数字助理」，打开「默认数字助理」，从列表中选择要使用的应用。

![在手机设置里搜索数字助理，然后选择应用](docs/images/choose.svg)

解锁手机，长按电源键。收起助理窗口，锁屏再解锁，然后再长按一次。**如果两次都能打开你选的助理，就不需要安装任何工具。**

### 2. 用电脑检查按键设置

如果长按仍会打开自带的助手，或者按键没有反应，请在电脑上检查原因。

1. 下载并解压 `AssistKeep.zip`。按照[连接指南](docs/Start.md)安装 Python（3.9 或更高版本）和 Android 调试工具（ADB）。
2. 打开解压后包含 `README.md` 和 `tools` 的文件夹，在该目录打开终端。
3. 通过 USB 数据线或无线调试连接手机。在终端运行 `adb devices`，确认设备旁边显示 `device`。

在同一个终端里运行以下命令。Windows 用户可以把 `python3` 换成 `py`。

```sh
python3 tools/assistkeep.py check
```

这条命令只读取设置，不会修改手机。检查结果会列出默认数字助理、正在运行的语音服务和电源键的长按设置。

### 3. 根据检查结果调整

不同手机的处理方式不同。只需按终端提示选择对应的操作。

| 检查结果 | 下一步 |
| --- | --- |
| 提示重新选择助理 | 回到手机设置，重新选择默认数字助理，再运行一次 `check`。 |
| 提示 `repair` | 先记下终端显示的原始设置，再按[荣耀设置指南](docs/Start.md#5-看终端提示选对应的操作)操作。修复会停用 YOYO，可能影响部分语音、翻译和 AI 键功能。 |
| 提示 `oppo-start` | 按照 [OPPO 设置指南](docs/OPPO.md)启动辅助程序。小布仍可使用，长按电源键改为唤醒默认助理。手机重启后需要用电脑重新启动辅助程序。 |
| 提示 `try-power` | 确认还有其他方法打开关机菜单，再按[试用步骤](docs/Brands.md#如果系统设置里没有合适的选项)备份并测试。 |
| 只支持检查 | 在手机设置里搜索「长按电源键」或「快捷手势」，查看[各品牌的设置位置](docs/Brands.md)。 |

调整后，按第 1 步的方法再试两次。请保留工具生成的备份文件，以便日后恢复。

## 在手机上打开 AssistKeep

AssistKeep 安装后不会在桌面上显示图标。打开手机的控制中心，点「编辑」，将「长按助理检查」添加到常用开关。以后点这个开关就能打开应用。

![在控制中心添加「长按助理检查」，打开后查看默认助理和电源键设置](docs/images/panel.svg)

如果想从 ChatGPT 换成 Claude，点「选择系统数字助理」，在列表中选中 Claude 即可。无需重新安装 AssistKeep。

如果想用回手机自带的助手，请先按[恢复说明](docs/Recovery.md)还原按键设置。直接卸载 AssistKeep 不会自动恢复原来的快捷方式。

## 从源码编译 APK

如果你只想使用手机应用或电脑工具，可以跳过本节。

在 macOS 或 Linux 上安装 JDK 17、Android SDK Platform 36 和 Android SDK Build-Tools 36.0.0。在项目根目录运行以下命令，将第一行的路径替换为本机的 Android SDK 目录。

```sh
export ANDROID_SDK_ROOT=/path/to/Android/sdk
./tools/build.sh
```

编译生成的文件位于 `build/AssistKeep-unsigned.apk`。安装前需要[为 APK 签名](docs/Release.md)。

[所有版本](https://github.com/zaoyichi-wq/AssistKeep/releases) · [手机应用使用说明](docs/Panel.md) · [权限与隐私](SECURITY.md) · [反馈问题](https://github.com/zaoyichi-wq/AssistKeep/issues) · [MIT 许可证](LICENSE)
