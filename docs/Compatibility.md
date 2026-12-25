# 兼容性、实现和验收

## 支持边界

| 对象 | 结论 |
| --- | --- |
| 荣耀 Magic8 Pro 国行，BKQ-AN10，MagicOS 11.0.0.125，Android 17 | 当前实机基线。主用户编号 0 |
| 同型号、同 API 的其他补丁版本 | 不按固件小版本阻断。仍须通过用户、系统包、助理服务和配置值校验，未逐版测试 |
| 同型号后续 Android 主版本 | 手机端暂停写入。电脑端仍可在确认用户和系统包身份后执行停用，暂停按键与服务写入 |
| Xiaomi / Redmi / POCO、OPPO、vivo / iQOO | [实验性诊断与长按试用](Brands.md)。APK 只读。电脑仅在严格条件下允许试改一项全局设置。无实机或 OTA 验证 |
| 未列入的设备、非主用户或不明荣耀系统包 | 暂不支持写入。APK 最低安装版本 API 33 不代表对应版本已验证 |
| 数字助理 | 支持 Android 选中的有效 VoiceInteractionService。仅注册 ASSIST Activity、语音识别服务、普通应用启动页的情况不主动绑定 |
| 锁屏及重启 | 验证了息屏再解锁后的实际长按。未测试绕过锁屏，也不尝试解锁。正常重启后已有配置保留 |
| OTA | 未执行真实系统刷写或升级。一次应用更新、一次模拟或一次重启不能证明今后所有固件都兼容 |

## 荣耀为什么要分两层

Android 保存用户停用软件的选择。实测在上述手机上，系统默认助理和实际语音交互服务可能不一致。仅修改语音服务后，YOYO 进程可能再次写回自己的服务。先保持 YOYO 对主用户停用，再让系统长按策略调用默认助理。

- 系统记录停用状态的实现可见 [AOSP Settings.java](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/services/core/java/com/android/server/pm/Settings.java)，另见 [PackageManager 状态定义](https://developer.android.com/reference/android/content/pm/PackageManager#COMPONENT_ENABLED_STATE_DISABLED_USER)。
- [系统权限定义](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/core/res/AndroidManifest.xml)区分修改设置和修改其他应用的启用状态。实机的 CHANGE_COMPONENT_ENABLED_STATE 保护级别为 signature、privileged 或 role，普通 APK 无法凭 WRITE_SECURE_SETTINGS 获得此权限。
- [Android 广播限制](https://developer.android.com/develop/background-work/background-tasks/broadcasts/broadcast-exceptions)允许接收开机完成事件。工具同时接收自己的 MY_PACKAGE_REPLACED。没有依赖其他应用更新时的隐式广播。手动开关磁贴由用户决定，参见[快捷设置文档](https://developer.android.com/develop/ui/views/quicksettings-tiles)。

## 默认助理解析

1. 手机读取当前用户的 `secure assistant`，解析完整或缩写组件名。只在该应用中查询注册的 `android.service.voice.VoiceInteractionService`。
2. 要求组件精确匹配、已启用、已导出、声明 `android.permission.BIND_VOICE_INTERACTION`，并有语音交互元数据。仅有应用名或图标不算匹配。
3. 电脑端使用 `cmd role get-role-holders` 对照 `secure assistant`，再解析 `cmd package query-services` 返回的 ServiceInfo。电脑端不解析 APK 的 XML 元数据，写入后进一步检查 `dumpsys voiceinteraction` 和 `dumpsys window policy`。手机端普通应用无权查看所有系统进程的实际绑定，面板显示的是配置状态。
4. 已选服务变化时，不沿用旧助理。选中「无」、不兼容应用、YOYO 或失效组件时，工具不会强行把其他提供商选为默认。单独执行停用操作不依赖任何候选助理。系统在软件被停用时可能自行调整指向该软件的角色。
5. 荣耀路径的 `invoke_hivoice_keypress_type` 仅识别空缺、power、none，`power_button_long_press` 仅识别空缺、4、5。未知值不覆盖。没有改变 `voice_recognition_service`、系统助理角色、双击目标和超长按菜单。
6. 新增品牌的电脑端在角色命令不可用时尝试解析 `dumpsys role`，仅认主用户的单一明确持有者。格式不明或有歧义时不试写。详见 [AOSP 角色状态输出](https://android.googlesource.com/platform/frameworks/base/+/a5d44e888dd8/services/core/java/com/android/server/role/RoleUserState.java)。没有借用荣耀的私有按键或停用命令。

使用者切换助理时，Android 自身负责日常同步。工具不会注册常驻监听器争抢按键。若厂商没有同步，使用面板手动检查。仅支持的荣耀机型可用电脑端 `repair --apply`。当前版本只处理语音交互服务，无法指定某个聊天、某个 dot，也不能保证不同助理的浮层样式相同。

## 已执行的验证

- 1.0.0 阶段在荣耀 Magic8 Pro 确认 YOYO 为用户停用状态，主用户的系统助理选择、语音服务与运行时绑定一致。首个测试提供商为 ChatGPT。息屏解锁后多次成功唤起官方助理窗口，用户也确认两次正常。随后的真实重启验证发生在安装检查工具之前。
- 1.1.0 离线模拟了新增品牌与不支持的厂商，覆盖厂商动作冲突、读取缺失、两轮会话、选择切换并切回、拒绝覆盖、原值缺失、回滚中断及跨构建备份保护。测试还检查了 APK 在新增品牌上即使已获写入权限也不会修复、访问 YOYO 包或发送荣耀通知。未在实机上安装本版本。
- 电脑端实机只读枚举包括 Claude 在内的兼容服务。没有在测试者手机上替换其默认助理。手机端已打开状态页并显示正确选择，确认没有注册桌面启动 Activity。
- `./tools/test.sh` 在合成数据中验证助理切换和切回、选择缺失、组件改名、无效权限、角色冲突、设置写入中选择变化、YOYO 被重新启用以及重复执行。合成用例不代表对应应用都在真机上完成了长按验收。
- 真实的 Guard 和 CheckReceiver 代码还在内存模拟环境中执行了开机与应用更新回调。验证了三项设置丢失、选择变化、无写入权限、YOYO 被重新启用、暂停修复以及跨主版本的处理。测试替身不随 APK 发布，也不代表厂商会投递广播。
- 未验证的情形包括系统完整 OTA、所有厂商的开机广播投递、用户强行停止后的事件、所有第三方语音会话。请在新增机型支持时提交下列最小验证记录。

## 新版本复测清单

- [ ] 保存个人初始值，确认手机型号、Android 主版本和主用户。
- [ ] 荣耀确认 YOYO 包仍是系统包。新增品牌确认本地按键选项、备用关机入口及试用前后策略。
- [ ] 对两个兼容服务分别选择、息屏解锁、长按两次，等待至少 15 秒并复查。
- [ ] 选择「无」或仅有 Activity 的应用，确认工具不采用旧值。
- [ ] 荣耀检查手机开机后面板中的检查来源和时间。新增品牌在重启后手动复测。
- [ ] 复核短按、双击目标及超长按策略。不要触发紧急呼叫。
- [ ] 公开结果前删除所有设备标识、时间戳、账户信息及完整日志。
