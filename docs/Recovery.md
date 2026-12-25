# 停止、恢复与排查

## 小米、OPPO、vivo

仅检查或观察不会改变设置。若通过电脑试用过长按，使用同一设备、同一系统构建和原备份恢复。卸载 APK 无法撤回 ADB 的写入。

```sh
python3 tools/assistkeep.py restore-power --apply --backup ../assistkeep-power.json
python3 tools/assistkeep.py check
```

断线后先重连。若已升级、没有备份或值已改变，请用厂商的长按电源键菜单核对，勿套用其他设备的原值。参见[品牌设置及恢复边界](Brands.md)。以下内容仅适用于受支持的荣耀设备。

## 荣耀只想更换默认助理

直接在系统设置中选择新的数字助理。无需更改 YOYO 停用状态。若长按没有同步，打开「长按助理检查」复查，或运行 `python3 tools/assistkeep.py check`。仅在确认希望停用 YOYO 且跟随当前选择时执行 `python3 tools/assistkeep.py repair --apply`。

## 关闭工具但保留当前设置

在面板关闭「允许修复助理设置」可保留只读检查。要撤销权限或卸载，用系统设置，或按需选择下列命令。卸载只删除工具自身，不会改回 YOYO。

```sh
adb shell pm revoke --user 0 dev.assistkeep.guard android.permission.WRITE_SECURE_SETTINGS
adb shell pm uninstall --user 0 dev.assistkeep.guard
```

## 恢复 YOYO

只有明确想恢复 YOYO 时才执行本节。先关闭或卸载 AssistKeep。重新启用 YOYO 后，厂商服务可能重新接管长按，桌面也可能出现它的快捷方式。不要为了测试而反复启停。

**改动前自行记录以下值，勿上传输出。** 恢复时优先使用系统界面的按键设置。

```sh
adb shell dumpsys package com.hihonor.magicvoice
adb shell settings get secure invoke_hivoice_keypress_type
adb shell settings get global power_button_long_press
adb shell settings get secure assistant
adb shell settings get secure voice_interaction_service
```

若原始包状态为系统默认（主用户 enabled=0），且原来的专用入口为 power、长按全局覆盖值为 null，可按下面的实测机型示例恢复。若原先为其他值，不要照抄。

```sh
adb shell pm default-state --user 0 com.hihonor.magicvoice
adb shell settings --user 0 put secure invoke_hivoice_keypress_type power
adb shell settings delete global power_button_long_press
```

如原先为用户明确启用（enabled=1），使用 `pm enable --user 0 com.hihonor.magicvoice` 恢复。若原先已停用，请保留停用状态。不要把 `null` 当字符串写回。需要改选助理时请在系统设置中选择，不要复制旧服务的组件名覆盖新选择。

## 仅有已授权的 Android Shell 时

如果手机已连接受信任的 ADB Shell，且确认是上述国行机型、用户 0 和已验证的系统包，也可先单独执行以下操作。无需 Python 或持续运行电脑。普通手机终端通常没有停用其他应用的权限。

```sh
am get-current-user
pm list packages -s --user 0 com.hihonor.magicvoice
```

只有上一组输出分别为 `0` 和 `package:com.hihonor.magicvoice`，并且你确定要停用 YOYO 时才继续。

```sh
pm disable-user --user 0 com.hihonor.magicvoice
pm list packages -d --user 0 com.hihonor.magicvoice
am start --user 0 -n dev.assistkeep.guard/.StatusActivity
```

若已安装手机端工具且已授权，可在面板检查并修复。没有兼容的系统选择时，先去数字助理设置中选择。工具不能自行建立调试连接，切勿将配对码或 ADB 密钥交给不受信任的软件。

## 常见问题

- **应用管理中能找到工具，但没有桌面图标。** 这是预期行为。使用控制中心的可选磁贴、异常通知或 `python3 tools/assistkeep.py panel`。手机厂商可能为无桌面入口的应用显示系统生成的管理快捷方式。
- **重启后未见新的检查时间。** 先在面板打开一次工具。检查系统通知权限、荣耀应用启动管理里的自启动开关和后台限制。被强行停止后需重新打开。没有通知不能证明检查已执行。
- **更新后又出现 YOYO。** 检查当前默认助理及手机型号，执行 `check`。若停用被撤销，执行 `repair --apply`。若提示 Android 主版本变化，请在同型号上只处理 YOYO 停用，待验证后再同步其他设置。
- **出现多台设备或未授权。** 只连接自己的手机。可用 `adb devices -l` 查看，给脚本传入 `-s DEVICE`。无线调试主页的连接端口与配对窗口的配对端口不同。重启后端口可能变化。
- **切换助理后仍提示不支持。** 申请助理角色与提供可用语音交互服务是两件事。检查该应用是否启用、是否需要登录或完成初始设置。请勿猜测类名、强行授权，或将角色改到不认识的包。
- **覆盖安装失败。** 解锁并检查系统安装提示，核对包名与签名。如签名不同，先确认软件来源后再决定是否卸载。卸载会删除本工具的本地偏好。
