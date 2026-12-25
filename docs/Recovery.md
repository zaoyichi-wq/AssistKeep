# 如何恢复原设置

[连接电脑](Start.md) · [返回首页](../README.md)

**只是想换助理？** 在手机设置中搜索「数字助理」，选择新的应用即可。无需卸载面板或重新启用 YOYO。

手机端开启的 OPPO 转接，请先回到「查看长按转接状态」，点「停止转接并还原小布开关」或「还原小布按键开关」。下文的电脑命令用于电脑启动的转接。

## 荣耀怎样恢复 YOYO？

以下命令仅适用于国行荣耀 Magic8 Pro BKQ-AN10 的主用户。先在手机面板关掉「自动恢复长按设置」。恢复后长按可能再次打开 YOYO，桌面也可能重新出现它的图标。

先找到修复前 `check` 显示的原值。没有记录时，优先在系统应用管理里启用 YOYO，并在系统设置里重新选择按键行为。**不要直接套用别人的原值。**

| 修复前记录的值 | 只运行对应这一行 |
| --- | --- |
| YOYO=0，原先由系统决定 | `adb shell pm default-state --user 0 com.hihonor.magicvoice` |
| YOYO=1，原先手动启用 | `adb shell pm enable --user 0 com.hihonor.magicvoice` |
| YOYO=3，原先已停用 | 不需要操作 |
| 专用入口=power | `adb shell settings --user 0 put secure invoke_hivoice_keypress_type power` |
| 专用入口=null | `adb shell settings --user 0 delete secure invoke_hivoice_keypress_type` |
| 专用入口=none | 不需要操作 |
| 长按=4 | `adb shell settings put global power_button_long_press 4` |
| 长按=null | `adb shell settings delete global power_button_long_press` |
| 长按=5 | 不需要操作 |

`null` 表示原先没有这项设置。不要写入字符串 `null`。长按的全局设置影响所有用户。最后在手机上重新选好数字助理，让系统同步服务，避免把旧助理写回去。

<details>
<summary>只想停用 YOYO，保留目前的按键设置</summary>

仅限上述荣耀型号的主用户。电脑工具先检查手机型号和系统包。执行后，YOYO 语音、部分 AI 键及翻译功能可能不可用。

```sh
python3 tools/assistkeep.py disable-yoyo --apply
```

此命令不指定助理，也不主动改写按键。若原助理就是 YOYO，Android 可能因它被停用而调整默认选择。

</details>

## 怎样恢复小布按键？

如果用过 `oppo-start`，请在原来的项目目录执行以下命令。转接会停止，小布按键恢复到备份的状态。你现在选的默认助理不会变。

```sh
python3 tools/assistkeep.py oppo-stop --apply
```

如果启动时用过 `--backup`，停止时也要指定同一份文件。备份不在了，可以在手机设置中搜索「小布唤醒」手动恢复。[查看详细步骤](OPPO.md)

## 其他品牌怎样撤销试用？

小米、OPPO、vivo 只运行过检查、观察或报告时，无需恢复。若用过 `try-power`，在原设备、原系统版本、原目录使用自己的备份。

```sh
python3 tools/assistkeep.py restore-power --apply --backup ../assistkeep-power.json
python3 tools/assistkeep.py check
```

若已升级、没有备份或设置被改过，请用手机的长按菜单核对。详见[试用和恢复](Brands.md)。

## 只想移除手机面板

在系统应用管理里查找「长按助理检查」并卸载。卸载只删除面板及其偏好，不会自动启用 YOYO 或恢复长按设置。

如需保留面板、只撤回写入权限，请用电脑执行下面的命令。

```sh
adb shell pm revoke --user 0 dev.assistkeep.guard android.permission.WRITE_SECURE_SETTINGS
```

## 常见问题

**安装后桌面找不到。** 这是预期行为。可以在控制中心添加快捷开关，或在电脑上运行 `python3 tools/assistkeep.py panel`。[看图打开面板](Panel.md)。

**更新后又打开 YOYO。** 打开[面板](Panel.md)，查看是否需要再次停用 YOYO。也可以按[电脑端提示](Start.md)处理。

**荣耀重启后没有通知。** 打开面板看上次检查时间，确认允许自启动、通知和后台运行。没有通知无法证明检查已执行。

**助理没有出现在列表中。** 先确认应用来源可信，已经启用并完成初始设置。只有普通启动页面的应用可能无法作为语音助理运行。`python3 tools/assistkeep.py list` 可以列出注册的候选服务。

**电脑找不到手机。** 查看[连接排查表](Start.md)。无线调试的配对端口和连接端口通常不同。
