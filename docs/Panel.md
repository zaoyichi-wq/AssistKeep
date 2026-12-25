# 在手机上设置长按唤醒

[返回首页](../README.md) · [电脑连接指南](Start.md) · [恢复与卸载](Recovery.md)

安装 [AssistKeep.apk](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.apk) 后，下拉控制中心，点「编辑」，添加「长按助理检查」。应用没有桌面图标。点这个快捷开关就能打开面板。

![添加快捷开关并打开面板](images/panel.svg)

先点「选择系统数字助理」，在 Android 里选好应用。返回面板，点「在手机上设置」。如果没有这个按钮，请查看[支持范围](Compatibility.md)。

## 连接 Shizuku

1. 安装 [Shizuku](https://shizuku.rikka.app/zh-hans/)，按[官方指南](https://shizuku.rikka.app/zh-hans/guide/setup/)启动 ADB 模式。已显示「正在运行」就可以直接继续。
2. 回到 AssistKeep，点「授权 Shizuku」，在弹窗中允许。首次授权后，应用会自动检查连接。之前已经授权过，点「检查连接」即可。
3. 如果显示「未连接」，点「打开 Shizuku」确认服务状态。手机重启后可能要重新启动 Shizuku。若曾拒绝授权，可在 Shizuku 的应用管理里重新允许。

无线调试一行仅显示系统状态。打开无线调试本身不会授予 AssistKeep 权限。AssistKeep 不发配对通知，也无需填写端口。若系统隐藏了无线调试状态，以 Shizuku 连接检查结果为准。

不使用 Shizuku 时，可以改用[电脑工具](Start.md)。

## 启用长按

检查连接只确认授权，不会调整按键。核对面板上的助理名称，点「启用长按唤醒」，看完提示后确认。收起浮层，息屏再解锁，试第二次长按。完成后可以关掉无线调试。

- **荣耀**会停用当前用户的 YOYO。可选的「同时授权开机和更新后修复助理设置」会授予系统设置写入权限。以后可以在面板关闭自动修复，关闭开关不会撤回权限。系统更新若重新启用 YOYO，需要再次手动启用长按。
- **OPPO**会保留小布，暂停它的电源键唤醒并启动本机辅助程序。重启后再点一次启用。点「停止并恢复原按键」可还原手机端保存的小布开关。若用电脑启动，请用[原电脑工具](OPPO.md)恢复。

想换助理，回到系统的「默认数字助理」重新选。选择「无」或不支持语音交互的应用时，AssistKeep 不会自动选择其他应用。

## 可选的电脑命令

已经连好 ADB 时，可以用 `python3 tools/assistkeep.py panel` 打开已安装的面板。需要授权荣耀自动修复时，也可以手动运行以下命令。

```sh
adb shell pm grant --user 0 dev.assistkeep.guard android.permission.WRITE_SECURE_SETTINGS
```

这项权限可修改多项系统设置。授权前请阅读[权限说明](../SECURITY.md)，撤销方法见[恢复指南](Recovery.md)。
