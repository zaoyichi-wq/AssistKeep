![AssistKeep · 长按电源键，唤起你选的助理](docs/images/assistkeep.svg)

**明明选了 ChatGPT，为什么长按电源键又打开了手机自带的助手？**

刚设置完，第一次长按还好好的。锁屏再解锁，原厂助手又回来了。有些手机会把语音服务改回去，有些则给电源键单独绑了一个助手。

AssistKeep 让长按电源键跟随 Android 自带的「默认数字助理」设置。以后想从 ChatGPT 换到 Claude，直接在系统里改就行。无需 Root，配好后可以断开电脑。

[**下载 APK**](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.apk)　·　[**下载源码和电脑工具**](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.zip)　·　[所有版本](https://github.com/zaoyichi-wq/AssistKeep/releases)　·　[English](docs/English.md)

**支持品牌**　荣耀、小米、Redmi、POCO、OPPO、vivo、iQOO。可用功能随系统版本而异。

## 怎么用

**先选助理。** 在手机设置里搜「数字助理」，选中你常用的应用。长按电源键试一下，锁屏解锁后再试一次。

![在设置里搜索数字助理，打开默认数字助理并选择应用](docs/images/choose.svg)

**长按还是打开原厂助手？** 下载上面的 ZIP，用数据线或无线调试[连接电脑](docs/Start.md)。电脑工具会检查按键指向哪里，再给出这台手机能用的操作。

**平时在手机上查看。** 装好 APK 后，下拉控制中心，点「编辑」，添加「长按助理检查」。它没有桌面图标。点「选择系统数字助理」就能换应用。首次调整按键需要电脑。

**长按一直打开小布？** 部分 ColorOS 手机支持[本地转接](docs/OPPO.md)。小布可以留着，长按跟随你选的助理。手机重启后需要电脑重新启动转接。

![在控制中心添加长按助理检查，点开查看默认助理和长按设置](docs/images/panel.svg)

## 从源码运行

解压 `AssistKeep.zip`，准备好 Python 3.9+ 和 ADB，在解压后的项目目录运行下面这行。Windows 可把 `python3` 换成 `py`。

```sh
python3 tools/assistkeep.py check
```

这一步只读取设置。需要调整时，按终端提示[继续操作](docs/Start.md)。想改回去，可以看[恢复方法](docs/Recovery.md)。

## 自己编译 APK

只用电脑工具可以跳过编译。在 macOS 或 Linux 上装好 JDK 17、Android SDK Platform 36 和 Build-Tools 36.0.0，把第一行路径换成本机的 SDK 目录。

```sh
export ANDROID_SDK_ROOT=/path/to/Android/sdk
./tools/build.sh
```

未签名的 APK 在 `build/AssistKeep-unsigned.apk`。要装到手机上，先[签名](docs/Release.md)，或直接下载上面的正式版。

[手机面板](docs/Panel.md) · [兼容性](docs/Compatibility.md) · [权限说明](SECURITY.md) · [反馈问题](https://github.com/zaoyichi-wq/AssistKeep/issues) · [MIT 许可](LICENSE)
