# 小米、OPPO、vivo 的长按电源键适配

**v1.1.0 实验功能**　这些品牌尚无本项目的真机验收记录。先用系统设置，再做只读检查。能正常使用时无需写入，也无需安装 APK。完整 OTA、锁屏直接唤醒和所有地区版本均未验证。

## 为什么同一个 Android 版本会有不同结果

[Android 16 的电源键实现](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android16-qpr2-release/services/core/java/com/android/server/policy/PhoneWindowManager.java)把电源菜单、语音入口、默认助理分别定义为 1、4、5。厂商可以在这些分支之前处理按键。单看 `power_button_long_press=5`，无法断定实体键实际打开哪个窗口。

还要区分 Android 的[默认助理角色](https://developer.android.com/reference/androidx/core/role/RoleManagerCompat#ROLE_ASSISTANT)与当前绑定的[语音交互服务](https://developer.android.com/reference/android/service/voice/VoiceInteractionService)。部分应用只提供 Activity。此时不替用户选择其他应用，也不试写按键。

| 系列 | 资料与证据范围 | v1.1.0 的处理 |
| --- | --- | --- |
| Xiaomi、Redmi、POCO | [小米海外帮助](https://www.mi.com/global/support/faq/details/KA-728047/)描述了快捷手势中的数字助理入口。[国行小米 14 社区记录](https://github.com/beav0team/hyperos-gemini-power-button/blob/main/README.md)在 HyperOS 3、Android 16 发现独立的按键动作 | 搜索「快捷手势」「长按电源键」。电脑只读 `system long_press_power_key`。如果是小爱、指定搜索、未知值或读取被拒，就不试写。不会把指定搜索当成通用入口 |
| OPPO | [国行 Find N5](https://www.oppo.com/cn/smartphones/series-find-n/find-n5/)展示长按唤起小布。[海外支持页](https://support.oppo.com/my/answer/?aid=neu3591)说明 Google 助理入口。[PJZ110 社区分析](https://github.com/Andrea-lyz/ColorOS-Assistant-Restore/blob/main/docs/technical-notes.zh.md)记录 ColorOS 16.1 可绕过默认助理直接调用厂商服务 | 搜索「长按电源键」「小布唤醒」。PJZ110 保守地只开放观察。其他机型也可能拦截，须复测 |
| vivo、iQOO | [vivo 客服](https://aikefu.vivo.com.cn/imgtextdata/ssr/imagetext/77778e44-1b97-11ee-ae9b-429743e92acb)说明 Jovi 的按键唤醒。[vivo 社区](https://bbs.vivo.com.cn/newbbs/thread/38877772)记录蓝心小V 的长按入口。[海外手册](https://asia-exstatic-vivofs.vivo.com/PSee2l50xoirPK7y/1727431071157/fb56ca15e5ae5423a2189aeb59ec6359.pdf#page=90)列出了另一组长按选项 | 搜索「按键唤醒」「长按电源键」。独立 AI 键不属于本工具范围。没有足够证据支持全系列共用一个私有开关 |

官方页面能说明相应机型或地区提供什么入口。社区记录用于识别可能的冲突，不能外推到所有机型。程序按厂商字段精确识别上述名称，忽略大小写。只标为 OPLUS 的设备、其他品牌及华为暂不纳入试用。荣耀沿用[独立规则](Compatibility.md)。

## 先在手机上检查

1. 在系统默认应用中选定信任的数字助理。若厂商有「系统默认数字助理」选项，优先使用它。记录原设置及关机菜单入口。只有厂商助手专用开关时，不要假定关闭开关就能改用其他助理。
2. 实际长按一次，收起浮层，息屏再解锁，等至少 15 秒再长按。若已满足需求，在系统里切换另一款兼容助理再复测，确认它会跟随。
3. 可选安装签名 APK。无需授予通知或写入设置权限。用 `panel` 或快捷设置磁贴打开，面板只显示配置及品牌提示。若系统禁止读取，使用电脑检查。

```sh
adb install -r --user 0 AssistKeep-v1.1.0.apk
python3 tools/assistkeep.py panel
```

## 电脑只读诊断

在项目根目录运行，前置条件见 [README](../README.md)。多台设备时在子命令前加 `-s DEVICE`。以下命令独立使用。

```sh
python3 tools/assistkeep.py check
python3 tools/assistkeep.py report
python3 tools/assistkeep.py observe
python3 tools/assistkeep.py verify-switch
```

- `check` 读取系统助理角色、选择、注册服务、实际绑定和长按策略。返回 0 表示配置匹配，2 表示需要复查，1 表示运行失败或检查中止。即使配置匹配，也需实际长按。
- `report` 输出可预览的 JSON。只含品牌组、API、已知类别及判断结果。`physical_result` 始终是 `unverified`，请在反馈中另行记录实测。此命令不联网。
- `observe` 先收起助理，按终端提示操作。每轮等到检测到会话再收起，两轮之间息屏再解锁。工具读取 `dumpsys voiceinteraction` 的组件、绑定及显示状态。每次等待会话出现或收起的时限为 45 秒，轮间等待 15 秒。无法观察到状态变化时只能判为未确认。请勿同时用语音、手势或其他按键启动助理。
- `verify-switch` 在当前助理上做两轮，再提示本人选择另一款兼容助理，最后手动切回原助理。每个阶段均需两轮。工具只读，若中途结束，手机保留你最后的选择。观察到会话也无法自动证明触发来源或浮层内容。

## 仅在需要时试改一项设置

**影响全机所有用户。** 仅限本人管理的设备。需要主用户 0、Android 13 至 17（API 33 至 37）、当前所选服务已绑定、无可见助理会话、无已知冲突。系统长按策略须明确为电源菜单或语音入口，且全局原值对应为 1、4 或未设置。另须能从策略读出超长按或电源加音量上键的备用菜单，并且本人已确认另有可靠关机入口。切勿反复连按电源键。没有可靠备用关机入口时请停止。

```sh
python3 tools/assistkeep.py try-power --apply --backup ../assistkeep-power.json
```

1. 实测备用关机菜单后退出，输入 `MENU` 才会继续。工具创建新备份，不覆盖已有文件。它仅把 `global power_button_long_press` 临时写成 `5`，不改助理角色、语音服务、厂商私有设置或系统包。
2. 复查实际策略和绑定。按提示完成两轮实体长按，确认浮层均正确且备用关机入口仍可用。只有输入 `KEEP` 并通过复查才保留。否则会尝试恢复，包括普通中断、超时、策略未生效、绑定变化等情况。
3. 断线、强制终止、关机或系统拒绝命令可使回滚来不及执行。**没有手机端倒计时或后台兜底。** 请保留原文件并在同一设备、同一系统构建上复查，必要时执行下列命令。原键不存在时恢复会删除该键。

```sh
python3 tools/assistkeep.py restore-power --apply --backup ../assistkeep-power.json
python3 tools/assistkeep.py check
```

若版本、设备或当前值不符，工具拒绝覆盖。若你事后自己也选择了同一个值 5，程序无法分辨来源，只有确实要恢复旧值时才执行。OTA 后重新检查系统菜单，不使用旧备份跨版本恢复。卸载 APK 不会改变电脑端设置。新品牌没有开机自动修复。

## 怎样反馈真机结果

在 GitHub 的兼容性模板中写明机型、地区、系统版本、菜单选项，粘贴审阅后的 `report` 输出，再分别记录两次长按、切换、切回、重启和恢复结果。没有做的项目标「未测」。只需说明结果，无需上传个人截图、完整日志、配对信息、设备标识或备份文件。
