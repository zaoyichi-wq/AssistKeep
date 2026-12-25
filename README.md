![AssistKeep · 长按电源键，唤起你选的助理](docs/images/assistkeep.svg)

简体中文 · [English](docs/English.md)

明明在设置里选了自己喜欢的数字助理，长按电源键却还是手机自带的助手。有时刚改完能用，锁屏再解锁，按键又被系统改了回去。

**AssistKeep 让长按电源键跟随 Android 的默认数字助理。** 以后想从 ChatGPT 换成 Claude，直接在系统设置里选就行。

[**下载手机版 APK**](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.apk)　·　[下载源码和电脑工具 ZIP](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.zip)

## 先选好助理

在手机设置里搜索「数字助理」，打开「默认数字助理」，选中你要用的应用。锁屏再解锁，长按电源键试一下。能正常打开，就不用再装工具了。

![在设置里搜索数字助理，然后选择应用](docs/images/choose.svg)

## 直接在手机上设置

部分荣耀和 OPPO 手机可以用 [Shizuku](https://shizuku.rikka.app/zh-hans/) 完成设置，无需 Root。**只安装 APK 不会改变按键。**

1. 先在 Shizuku 中启动服务，确认它显示「正在运行」。如果还没用过 Shizuku，可以看[官方启动指南](https://shizuku.rikka.app/zh-hans/guide/setup/)。
2. 安装 AssistKeep。下拉控制中心，点「编辑」，添加「长按助理检查」。应用没有桌面图标。
3. 点这个开关，进入「在手机上设置」，点「授权 Shizuku」并允许。应用会自动检查连接。
4. 核对当前助理，点「启用长按唤醒」并确认。解锁后长按电源键试一下。

AssistKeep 只显示无线调试状态，无需在这里配对或填写端口。没有 Shizuku 也可以用[电脑工具](#使用电脑工具)。

![在控制中心添加「长按助理检查」，打开面板查看按键设置](docs/images/panel.svg)

## 哪些手机可以用？

| 品牌 | 能做什么 |
| --- | --- |
| 荣耀 | 在支持的系统上停用 YOYO，让按键跟随默认助理。部分语音、翻译和 AI 键功能会受影响。系统升级后若 YOYO 恢复，需再次启用。 |
| OPPO | 在支持的 ColorOS 上保留小布，用本机辅助程序处理长按。锁屏时不响应，重启后需重新启用。[使用和恢复](docs/OPPO.md) |
| 小米、Redmi、POCO、vivo、iQOO 及其他部分 OPPO | 查看按键设置。部分系统可以用电脑备份并试调长按功能。[各品牌设置位置](docs/Brands.md) |

手机版需要 Android 13 或更高版本。具体功能取决于[机型和系统版本](docs/Compatibility.md)。看不到「在手机上设置」时，请先查看兼容性说明。

用完可以关闭无线调试。想换回原厂助手，请先[恢复按键](docs/Recovery.md)。卸载应用不会自动还原系统设置。

## 使用电脑工具

下载并解压 ZIP，按照[连接指南](docs/Start.md)准备 Python 3.9 及以上版本和 ADB。在解压目录打开终端，运行下面的命令。Windows 可以将 `python3` 换成 `py`。

```sh
python3 tools/assistkeep.py check
```

这一步只读取设置。根据结果和终端提示操作，保留生成的备份。用手机启用的 OPPO 辅助程序也请用手机停止。

## 从源码编译

在 macOS 或 Linux 上准备 JDK 17、Python 3.9+、curl、Android SDK Platform 36 和 Build-Tools 36.0.0。将第一行换成自己的 SDK 路径。

```sh
export ANDROID_SDK_ROOT=/path/to/Android/sdk
./tools/test.sh
./tools/build.sh
```

首次编译会下载并校验依赖，生成 `build/AssistKeep-unsigned.apk`。自行编译的安装包需要[签名](docs/Release.md)。

[所有版本](https://github.com/zaoyichi-wq/AssistKeep/releases) · [权限与隐私](SECURITY.md) · [反馈问题](https://github.com/zaoyichi-wq/AssistKeep/issues) · [项目许可](LICENSE) · [第三方许可](NOTICE.txt)
