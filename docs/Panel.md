# 手机面板怎么用

[返回首页](../README.md) · [连接电脑](Start.md) · [关闭与卸载](Recovery.md)

手机面板叫 **长按助理检查**，支持 Android 13 及以上。它能显示设置，电脑还能核对系统实际运行的助理。只用电脑检查时不用装 APK。

## 安装并打开

1. 下载安装 [AssistKeep.apk](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.apk)。
2. 下拉控制中心，点「编辑」，把「长按助理检查」添加到常用开关。
3. 点一下这个开关。首次安装后请至少打开一次。

![从控制中心打开面板，查看默认助理和长按设置](images/panel.svg)

想换助理时，点「选择系统数字助理」，在系统设置里选好，再回到面板。

看到「小布电源键唤醒」时，可以同时查看 Android 默认助理和小布按键。如果电脑已经[开启本地转接](OPPO.md)，关掉「允许长按唤起助理」即可暂停响应。要退出辅助程序、恢复原按键，请用电脑执行停止命令。

如果手机没有显示开关，也可以在电脑上打开已安装的面板。

```sh
python3 tools/assistkeep.py panel
```

还没安装时，也可以把 APK 放在电脑工具的解压目录，连接手机后执行以下两行。

```sh
adb install -r --user 0 AssistKeep.apk
python3 tools/assistkeep.py panel
```

## 面板里有「异常通知」时

在手机的应用管理中找到「长按助理检查」，允许通知和自启动。收到开机完成或本应用更新事件时，它会检查一次。系统限制自启动、强行停止应用或关闭通知，都可能让提醒无法出现。

| 面板显示 | 下一步 |
| --- | --- |
| 配置正常 | 解锁后实测两次长按 |
| 需重新停用 YOYO | [连接电脑](Start.md)，按终端提示修复 |
| 请检查默认数字助理 | 在系统设置重新选择，回到面板检查 |
| 需要设置写入权限 | 可以继续用电脑修复，也可阅读下方可选授权 |

## 面板里有「允许修复助理设置」时

只想看状态或接收提醒，就跳过这一步。没有这个开关也不用授权。

`WRITE_SECURE_SETTINGS` 能修改多项系统设置，权限范围较大。了解[权限说明](../SECURITY.md)并信任安装的版本后，才考虑用自己的电脑授权。

```sh
adb shell pm grant --user 0 dev.assistkeep.guard android.permission.WRITE_SECURE_SETTINGS
python3 tools/assistkeep.py panel
```

授权后默认开启「允许修复助理设置」。系统升级后，如果只是长按设置变了，面板可以尝试恢复。如果系统重新启用了 YOYO，需要再用电脑处理。

要暂停自动修复，关掉面板里的开关。要撤回系统权限，再执行下面这行。

```sh
adb shell pm revoke --user 0 dev.assistkeep.guard android.permission.WRITE_SECURE_SETTINGS
```
