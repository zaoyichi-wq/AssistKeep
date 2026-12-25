# 第一次用电脑连接手机

[返回图文首页](../README.md) · [手机面板](Panel.md) · [恢复原设置](Recovery.md)

准备一台你信任的电脑和自己的手机。用数据线最简单。只检查时，手机上不用装 AssistKeep。

## 1. 准备两个文件夹

1. 下载并解压 [AssistKeep.zip](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.zip)。打开里面同时有 `README.md` 和 `tools` 的文件夹。已下载源码可以跳过这一步。
2. 安装 [Python 3.9 或更高版本](https://www.python.org/downloads/)。已经安装就跳过。
3. 下载 Google 的 [Android 平台工具](https://developer.android.com/tools/releases/platform-tools)。解压后，把整个 `platform-tools` 文件夹放到 `tools` 旁边。电脑已有可用的 `adb` 可以跳过这一步。

```text
AssistKeep-v1.2.0/
├── README.md
├── tools/
│   └── assistkeep.py
└── platform-tools/
    └── adb 或 adb.exe
```

## 2. 在这个文件夹打开终端

**Windows**　打开上面的文件夹，在资源管理器地址栏输入 `powershell`，按回车。在打开的窗口逐行执行。第一行只对这个窗口生效。

```powershell
$env:Path += ";$PWD\platform-tools"
py --version
adb version
```

**macOS / Linux**　在终端输入 `cd` 和一个空格，把上面的文件夹拖进终端，再按回车。然后运行以下三行。

```sh
export PATH="$PATH:$PWD/platform-tools"
python3 --version
adb version
```

两条版本命令都有输出就可以继续。后续命令都在同一个窗口执行。Windows 如使用 `py`，请把文档里的 `python3` 换成 `py`。找不到命令时，先确认文件夹没有多解压一层。

## 3. 连接手机，选一种方式即可

### 数据线

1. 在手机设置里打开「开发者选项」。找不到时，在「关于手机」连续点按版本号，按手机提示开启。
2. 开启「USB 调试」。用支持传输数据的线连接电脑，保持手机解锁。
3. 在电脑执行 `adb devices`。如果手机弹出授权框，确认是自己的电脑后点「允许」。再执行一次。

### 无线调试

手机和电脑连接同一个可信 Wi-Fi。打开「开发者选项 → 无线调试 → 使用配对码配对设备」。

1. 把下面的 `IP:配对端口` 整体换成配对弹窗显示的地址。运行后在终端输入临时配对码，不要公开配对码。
2. 配对成功后，回到无线调试主页。第二行使用**主页**显示的地址，端口通常与配对弹窗不同。如果电脑已自动连接可跳过第二行。

```sh
adb pair IP:配对端口
adb connect IP:连接端口
adb devices
```

## 4. 看连接结果

| `adb devices` 的输出 | 下一步 |
| --- | --- |
| 设备名旁边显示 `device` | 已连接，可以检查 |
| `unauthorized` | 解锁手机，确认调试授权，再检查 |
| `offline` 或没有设备 | 检查数据线或无线调试主页的新端口，重新连接 |
| 多个设备 | 断开其他设备，只留下要操作的手机。熟悉 ADB 时也可以在子命令前加 `-s 设备标识` |

```sh
python3 tools/assistkeep.py check
```

## 5. 看终端提示，选对应的操作

**设置已经一致**　收起助理，锁屏再解锁，长按电源键。能打开你选的应用就完成了。

**提示重新选择助理**　回到系统设置，在「默认数字助理」里选好应用，再运行 `check`。

**提示可以使用 `oppo-start`**　安装同版本 APK，按[小布按键设置](OPPO.md)开启转接。要用回原来的按键，按同一页的步骤停止并还原。

**提示可以试用 `try-power`**　看[试用和恢复步骤](Brands.md)。试用会备份原值，退出时可以还原。没有其他方式打开关机菜单时，请保持原样。

**提示可以修复 `repair --apply`**　先记下终端显示的原值，确认还有其他方式打开关机菜单。只有出现这个提示时才使用下面的命令。

> 修复会先停用主用户的 YOYO，应用和数据会保留。语音、AI 键和部分翻译功能可能受影响。后续步骤失败时，YOYO 也可能已经停用。要撤销请看[恢复说明](Recovery.md)。

```sh
python3 tools/assistkeep.py repair --apply
```

完成后长按试一下，再锁屏解锁试一次。用完可以断开电脑、关闭 USB 调试和无线调试。不要公开含设备标识、地址或应用包名的完整终端输出。

更多细节见 [Android 官方 ADB 指南](https://developer.android.com/tools/adb)。
