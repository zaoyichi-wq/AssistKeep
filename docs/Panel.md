# 手机面板怎么用

[返回首页](../README.md) · [连接电脑](Start.md) · [关闭与卸载](Recovery.md)

手机面板叫 **长按助理检查**，支持 Android 13 及以上。它能显示设置，电脑还能核对系统实际运行的助理。完成首次修复不需要安装面板。

## 安装并打开

1. 从 [GitHub 版本页](https://github.com/zaoyichi-wq/AssistKeep/releases/latest) 下载 APK，确认来源后安装。想核对签名，可看[发布指南](Release.md)。
2. 下拉控制中心，点「编辑」，把「长按助理检查」添加到常用开关。
3. 点一下这个开关。首次安装后请至少打开一次。

![控制中心添加开关，点开后查看荣耀的配置状态](images/panel.svg)

如果手机没有显示开关，也可以在电脑上打开已安装的面板。

```sh
python3 tools/assistkeep.py panel
```

还没安装时，也可以把 APK 放在电脑工具的解压目录，连接手机后执行以下两行。

```sh
adb install -r --user 0 AssistKeep-v1.1.1.apk
python3 tools/assistkeep.py panel
```

## 荣耀 Magic8 Pro 如何接收提醒

在手机的应用管理中找到「长按助理检查」，允许通知和自启动。收到开机完成或本应用更新事件时，它会检查一次。系统限制自启动、强行停止应用或关闭通知，都可能让提醒无法出现。

| 面板显示 | 下一步 |
| --- | --- |
| 配置正常 | 解锁后实测两次长按 |
| 需重新停用 YOYO | 回到[首页第三步](../README.md)，用电脑修复 |
| 请检查默认数字助理 | 在系统设置重新选择，回到面板检查 |
| 需要设置写入权限 | 可以继续用电脑修复，也可阅读下方可选授权 |

## 荣耀可选的自动修复

只想看状态或接收提醒就跳过这一步。小米、OPPO、vivo 系列面板只读，无需授权。

`WRITE_SECURE_SETTINGS` 能修改多项系统设置，权限范围较大。了解[权限说明](../SECURITY.md)并信任安装的版本后，才考虑用自己的电脑授权。

```sh
adb shell pm grant --user 0 dev.assistkeep.guard android.permission.WRITE_SECURE_SETTINGS
python3 tools/assistkeep.py panel
```

授权后默认开启「允许修复助理设置」。只有 YOYO 仍停用、当前助理可用且设置值可识别时，面板才会在检查时修复按键与语音服务。它无法自行停用被系统重新启用的 YOYO。没有验证完整系统升级。

要暂停自动修复，关掉面板里的开关。要撤回系统权限，再执行下面这行。

```sh
adb shell pm revoke --user 0 dev.assistkeep.guard android.permission.WRITE_SECURE_SETTINGS
```
