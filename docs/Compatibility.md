# 兼容性和测试记录

第一次使用请先看[图文首页](../README.md)。这里记录哪些功能已经在真机上验证，以及工具何时会停止操作。

手机端的「在手机上设置」通过 Shizuku 的 ADB 模式操作，只显示无线调试状态。开机时不会自行发起调试连接。升级后如厂商重新启用了系统助手，请再次手动启用。

## 支持边界

| 对象 | 结论 |
| --- | --- |
| 荣耀 Magic8 Pro 国行，BKQ-AN10，MagicOS 11.0.0.125，Android 17 | 当前实机基线。主用户编号 0 |
| 同型号、同 API 的其他补丁版本 | 不按固件小版本阻断。仍须通过用户、系统包、助理服务和配置值校验，未逐版测试 |
| 同型号后续 Android 主版本 | 手机端暂停写入。电脑端仍可在确认用户和系统包身份后执行停用，暂停按键与服务写入 |
| OPPO Find X10 Pro Max，PMX110，ColorOS V17.0.0，Android 17 | 支持主用户[小布按键转接](OPPO.md)。只在解锁时响应，重启后需重新启动辅助程序 |
| Xiaomi / Redmi / POCO、其他 OPPO、vivo / iQOO | [检查与长按试用](Brands.md)。只有满足条件才允许试调一项全局设置。PJZ110 只检查 |
| 未列入的设备、非主用户或不明荣耀系统包 | 暂不支持写入。APK 最低安装版本 API 33 不代表对应版本已验证 |
| 数字助理 | 支持 Android 选中的有效 VoiceInteractionService。仅注册 ASSIST Activity、语音识别服务、普通应用启动页的情况不主动绑定 |
| 荣耀息屏与重启 | 已验证息屏再解锁后的实际长按，正常重启后已有配置保留。未验证锁屏直接唤起 |
| OTA | 未执行真实系统刷写或升级。一次应用更新、一次模拟或一次重启不能证明今后所有固件都兼容 |

## 为什么关掉小布以后，长按也可能没反应？

在这台 OPPO 上，Android 已绑定所选服务，长按策略也是默认助理，但 ColorOS 仍会单独分派按键。开启 `secure speech_assist_power_wakeup` 会唤起小布。关闭后，实体键仍有长按事件，系统并没有自动把事件交给所选服务。强制写入全局值 5 也没解决。

本地辅助程序只接收系统进程发出的特定长按信号。它核对主用户、屏幕、解锁状态、当前角色、已选组件与实际绑定。手机端再次校验已注册的服务，通过 [Activity.showAssist](https://developer.android.com/reference/android/app/Activity#showAssist(android.os.Bundle)) 请求系统展示当前助理。手机锁定、没有可用助理或系统已显示助理会话时不再转接。系统更新如果改变事件格式，需重新适配。

## 荣耀为什么要分两层

Android 保存用户停用软件的选择。实测在上述手机上，系统默认助理和实际语音交互服务可能不一致。仅修改语音服务后，YOYO 进程可能再次写回自己的服务。先保持 YOYO 对主用户停用，再让系统长按策略调用默认助理。

- 系统记录停用状态的实现可见 [AOSP Settings.java](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/services/core/java/com/android/server/pm/Settings.java)，另见 [PackageManager 状态定义](https://developer.android.com/reference/android/content/pm/PackageManager#COMPONENT_ENABLED_STATE_DISABLED_USER)。
- [系统权限定义](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/core/res/AndroidManifest.xml)区分修改设置和修改其他应用的启用状态。实机的 CHANGE_COMPONENT_ENABLED_STATE 保护级别为 signature、privileged 或 role，普通 APK 无法凭 WRITE_SECURE_SETTINGS 获得此权限。
- [Android 广播限制](https://developer.android.com/develop/background-work/background-tasks/broadcasts/broadcast-exceptions)允许接收开机完成事件。工具同时接收自己的 MY_PACKAGE_REPLACED。没有依赖其他应用更新时的隐式广播。手动开关磁贴由用户决定，参见[快捷设置文档](https://developer.android.com/develop/ui/views/quicksettings-tiles)。

## 如何确认选对了助理？

系统选择、语音服务和电源键可能指向不同应用。电脑对照这三处，手机面板显示设置，手机端授权后还会核对助理角色。只有自己按过实体键，才知道最终打开了谁。

<details>
<summary>查看开发者用的检查条件和系统字段</summary>

1. 手机读取当前用户的 `secure assistant`，解析完整或缩写组件名。只在该应用中查询注册的 `android.service.voice.VoiceInteractionService`。
2. 要求组件精确匹配、已启用、已导出、声明 `android.permission.BIND_VOICE_INTERACTION`，并有语音交互元数据。仅有应用名或图标不算匹配。
3. 电脑端使用 `cmd role get-role-holders` 对照 `secure assistant`，再解析 `cmd package query-services` 返回的 ServiceInfo。电脑端不解析 APK 的 XML 元数据，写入后进一步检查 `dumpsys voiceinteraction` 和 `dumpsys window policy`。手机端普通应用无权查看所有系统进程的实际绑定，面板显示的是配置状态。
4. 已选服务变化时，不沿用旧助理。选中「无」、不兼容应用、YOYO 或失效组件时，工具不会强行把其他提供商选为默认。单独执行停用操作不依赖任何候选助理。系统在软件被停用时可能自行调整指向该软件的角色。
5. 荣耀路径的 `invoke_hivoice_keypress_type` 仅识别空缺、power、none，`power_button_long_press` 仅识别空缺、4、5。未知值不覆盖。没有改变 `voice_recognition_service`、系统助理角色、双击目标和超长按菜单。
6. 新增品牌的电脑端在角色命令不可用时尝试解析 `dumpsys role`，仅认主用户的单一明确持有者。格式不明或有歧义时不试写。详见 [AOSP 角色状态输出](https://android.googlesource.com/platform/frameworks/base/+/a5d44e888dd8/services/core/java/com/android/server/role/RoleUserState.java)。没有借用荣耀的私有按键或停用命令。

使用者切换助理时，Android 自身负责日常同步。只有手动启动 OPPO 本地转接后，才会有辅助进程等待长按。仅支持的荣耀机型可用电脑端 `repair --apply`。当前版本只处理语音交互服务，无法指定某个聊天或某个 dot，浮层样式由各助理决定。

</details>

## 已经测过什么？

| 测试 | 结果 |
| --- | --- |
| 荣耀真机，1.0.0 阶段 | YOYO 已停用，助理服务与系统选择一致。多次息屏解锁后长按都能打开 ChatGPT。用户确认普通重启后仍正常，重启测试发生在安装面板之前 |
| 其他助理 | 在同一台手机上能列出 Claude 的兼容服务。没有把手机默认改成 Claude，也没有验证其实体键唤起 |
| 手机面板 | 在上述荣耀设备打开过状态页，显示正确的选择。应用未注册桌面启动入口 |
| 1.1.0 离线测试 | 用模拟设备验证了厂商差异、助理切换并切回、两轮会话、原值恢复、回滚中断和版本变化。新增品牌不会收到荣耀通知或执行荣耀写入 |
| 1.1.1 离线测试 | 验证了原值提示、中文状态、归档和签名构建。手机端仅更新版本号，没有新增实机测试 |
| OPPO 真机和 1.2.0 | 设备上的测试版配合临时转接，实体键和息屏解锁后的第二次长按均显示了 ChatGPT 助理浮层。停止后复查了原按键开关。正式版启动、停止、去重、切换及恢复流程另有离线回归测试 |

自动化测试也用模拟系统调用了实际的开机检查代码，覆盖权限缺失、选择变化和 YOYO 被重新启用等情况。它无法证明厂商一定投递开机广播。完整系统升级、所有第三方应用以及被强行停止后的行为都没有真机结论。

## 新版本复测清单

- [ ] 保存个人初始值，确认手机型号、Android 主版本和主用户。
- [ ] 荣耀确认 YOYO 包仍是系统包。新增品牌确认本地按键选项、备用关机入口及试用前后策略。
- [ ] 对两个兼容服务分别选择、息屏解锁、长按两次，等待至少 15 秒并复查。
- [ ] 选择「无」或仅有 Activity 的应用，确认工具不采用旧值。
- [ ] 荣耀检查手机开机后面板中的检查来源和时间。新增品牌在重启后手动复测。
- [ ] 复核短按、双击目标及超长按策略。不要触发紧急呼叫。
- [ ] 公开结果前删除所有设备标识、时间戳、账户信息及完整日志。
