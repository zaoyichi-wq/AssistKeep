![AssistKeep · 长按电源键，唤起你选的助理](docs/images/assistkeep.svg)

简体中文 · [English](docs/English.md)

明明在设置里选了自己喜欢的数字助理，长按电源键却还是手机自带的助手。有时刚改完能用，锁屏再解锁，按键又被系统改了回去。

**AssistKeep 让长按电源键跟随 Android 的默认数字助理。** 以后想从 ChatGPT 换成 Claude，直接在系统设置里选就行。

[**下载手机版 APK**](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.apk)　·　[下载源码和电脑工具 ZIP](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.zip)

## 先选好助理

在手机设置里搜索「数字助理」，打开「默认数字助理」，选中你要用的应用。锁屏再解锁，长按电源键试一下。能正常打开，就不用再装工具了。

![在设置里搜索数字助理，然后选择应用](docs/images/choose.svg)

## 打开面板，看看长按会唤起谁

安装 APK 后，下拉控制中心，点「编辑」，添加「长按助理检查」。应用没有桌面图标，以后点这个开关就能打开。

**看到「配置正常」就可以直接使用。** 想换一个应用，点「更换默认助理」。每次打开面板或从系统设置返回，显示的都是最新状态。

| 面板上看到的情况 | 接下来怎么做 |
| --- | --- |
| 没选助理，或语音服务不可用 | 点「选择默认助理」，从系统列表里选一个支持数字助理的应用。 |
| YOYO 可能接管长按 | 点「查看停用 YOYO 的影响」。确认可以停用整个 YOYO 智能体后，再按页面提示操作。 |
| YOYO 已停用，按键或语音服务不对 | 点「恢复长按设置」或「同步语音服务」。页面会列出这一次要改的内容。 |
| 小布接管长按，或关闭小布唤醒后按键没有反应 | 点「查看长按转接状态」。按提示启动转接，保留小布应用。 |

只查看配置、更换默认助理都不用授权。需要修改受保护的设置时，按提示启动并授权 [Shizuku](https://shizuku.rikka.app/zh-hans/guide/setup/)，也可以用[电脑工具](#使用电脑工具)。[自动恢复开关有什么用？](docs/Panel.md)

![在控制中心添加「长按助理检查」，打开面板查看按键设置](docs/images/panel.svg)

## 哪些手机可以用？

| 品牌 | 能做什么 |
| --- | --- |
| 荣耀 | 在支持的系统上停用 YOYO，让按键跟随默认助理。部分语音、翻译和 AI 键功能会受影响。系统升级后若 YOYO 恢复，需再次确认停用 YOYO。 |
| OPPO | 在支持的 ColorOS 上保留小布，用本机辅助程序处理长按。锁屏时不响应，重启后需重新启动转接。[使用和恢复](docs/OPPO.md) |
| 小米、Redmi、POCO、vivo、iQOO 及其他部分 OPPO | 查看按键设置。部分系统可以用电脑备份并试调长按功能。[各品牌设置位置](docs/Brands.md) |

手机版需要 Android 13 或更高版本。具体功能取决于[机型和系统版本](docs/Compatibility.md)。部分机型只提供检查和设置指引。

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
