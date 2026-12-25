# AssistKeep · 长按电源键，跟随系统数字助理

[English](docs/English.md) · [小米 / OPPO / vivo](docs/Brands.md) · [兼容性和测试](docs/Compatibility.md) · [恢复步骤](docs/Recovery.md) · [权限说明](SECURITY.md) · [发布指南](docs/Release.md)

系统里已经换了数字助理，长按电源键却还会打开原厂助手。AssistKeep 检查用户选中的助理、系统实际绑定的服务和按键策略，帮助你找到原因。**不指定助理品牌。**

| 设备 | 当前支持 | 从哪里开始 |
| --- | --- | --- |
| 荣耀 Magic8 Pro 国行 BKQ-AN10 | 已有真机基线。停用 YOYO、检查绑定、按条件修复 | [荣耀配置](#honor) |
| 小米 / Redmi / POCO | 实验性。识别独立快捷动作，检测可能的拦截 | [按键诊断](docs/Brands.md) |
| OPPO | 实验性。检查系统策略，已知冲突机型只观察 | [按键诊断](docs/Brands.md) |
| vivo / iQOO | 实验性。检查系统绑定，引导核对专属按键唤醒 | [按键诊断](docs/Brands.md) |

**新增系列均未真机验证。** 手机端只读，无需授予写入权限。电脑端可进行两轮实体键观察和手动切换验证。仅在有备用关机入口、服务已绑定等条件成立且本人确认后，可备份并试改一项 Android 全局设置。不会停用小爱、小布或蓝心小V。系统若直接拦截按键，通用策略可能无效。华为及其他未列出的厂商暂不支持。

<a id="honor"></a>

## 荣耀 Magic8 Pro

荣耀的两项操作相互独立。

1. 通过本人授权的 ADB，**只为主用户停用 YOYO 智能体**，保留安装包和数据。
2. 长按电源键沿用 Android 的**当前默认数字助理**。更换助理后重新读取系统选择，不记录上一次助理作为回退值。

以 ChatGPT、Claude 为例，选择哪个兼容服务就跟随哪个。没有选择、只有普通 Activity、服务已失效或权限不匹配时，不擅自选择替代应用。工具校验系统登记的服务和权限，不替第三方应用背书。

> **适用范围**　已验证的设备为国行荣耀 Magic8 Pro（BKQ-AN10，MagicOS 11，Android 17 / API 37）主用户。通用的是助理选择逻辑。其他手机、海外固件和新的 Android 主版本尚未实测。

### 荣耀的开机与升级处理

| 情况 | 工具行为 |
| --- | --- |
| 手机日常使用或正常重启 | 依靠系统保存的停用状态，电脑可以断开 |
| 选了新的兼容助理 | Android 优先处理切换。复查时只认当前选择 |
| 同一 Android 主版本升级后，YOYO 仍停用但按键设置丢失 | 手机端收到开机事件、已授权且符合条件时可修复 |
| 系统更新重新启用了 YOYO | 手机端发现后提示，电脑执行一次 `repair --apply` |
| 未选兼容服务 | 电脑端仍可单独停用 YOYO，保留用户的助理选择 |
| 更换机型、关键设置值未知或权限受限 | 停止相应写入，提示复核 |

**限制**　无法承诺所有 OTA 后始终停用。普通 APK 无权停用其他系统应用。通知需要系统允许通知、工具已激活且系统实际投递了事件。不会持续轮询，不保证能实时发现一次单独的 YOYO 更新。停用 YOYO 可能影响它的语音功能、AI 键入口及部分翻译功能。不会移除其他荣耀应用，也不会修改双击、紧急呼叫或超长按关机配置。

## 快速开始

需要 Python 3.9+ 和 [官方 Android Platform-Tools](https://developer.android.com/tools/releases/platform-tools)。先在自己控制的手机上使用 USB 调试或[无线调试](https://developer.android.com/tools/adb#wireless)授权电脑，在手机「设置 → 默认应用 → 数字助理」选择要用的助理。菜单名可能随版本变化。运行以下命令时位于仓库根目录。

### 1. 只读检查

```sh
adb devices -l
python3 tools/assistkeep.py check
python3 tools/assistkeep.py list
```

如果存在多个 ADB 连接，在子命令之前加 `-s DEVICE`。列表列出符合基础服务条件的候选项，不代表每款应用的语音会话都已实测。首次配置前 `check` 返回 2 表示有待处理项。

### 2. 小米、OPPO、vivo 先验证长按

```sh
python3 tools/assistkeep.py report
python3 tools/assistkeep.py observe
```

请看[品牌差异、切换测试和恢复原值](docs/Brands.md)。这些品牌不执行下面的荣耀配置及授权命令。

### 3. 荣耀专用配置

确认接受 YOYO 相关功能停用后再执行。两个命令按目的选一个。

```sh
# 仅停用 YOYO，保留当前按键和语音配置
python3 tools/assistkeep.py disable-yoyo --apply

# 保持 YOYO 停用，并跟随已选的兼容助理修复按键和服务
python3 tools/assistkeep.py repair --apply
```

`repair` 先处理 YOYO。即使后续发现没有合适的助理，YOYO 仍会保持停用。工具不会写入 `secure assistant`，不会添加、删除或重置系统助理角色。按键已符合预期时不重复写入。

### 4. 荣耀可选的手机端检查工具

仅安装你信任的 APK。可从源码构建，或核对维护者发布的散列和签名后安装。示例中将 APK 放在仓库根目录并命名为 `AssistKeep.apk`。若你下载的是带版本的文件，请对应替换文件名。

```sh
adb install -r --user 0 AssistKeep.apk
adb shell pm grant --user 0 dev.assistkeep.guard android.permission.POST_NOTIFICATIONS
python3 tools/assistkeep.py panel
```

默认不申请联网、无障碍、设备管理员或 Root。无桌面启动项。可从控制中心编辑列表添加「长按助理检查」磁贴，也能用 `panel` 打开。可在系统应用管理里关闭通知、强行停止或卸载。初次安装后请打开一次面板。在荣耀的应用启动管理中为本工具允许自启动，避免被后台管理阻止。

**可选写入权限**　以下授权范围大于三项设置本身。请先阅读 [SECURITY.md](SECURITY.md)。授权后默认开启自动修复，可在面板关闭。不开启写入权限也可使用电脑修复。

```sh
adb shell pm grant --user 0 dev.assistkeep.guard android.permission.WRITE_SECURE_SETTINGS
python3 tools/assistkeep.py panel
```

确认无误后可关闭无线调试。[仅有已授权 Android Shell 时的操作](docs/Recovery.md)也可用来单独停用 YOYO。切换默认助理后无需重新安装。若手机厂商未同步实际服务，在面板点击「检查并修复设置」，或在电脑复查。

### 5. 验收

1. 在其他应用中长按电源键约半秒，核对助理浮层。
2. 息屏、解锁、长按，收起浮层，等至少 15 秒再试一次。
3. 再运行 `check`，确认默认角色、选中组件、实际服务和电源键策略一致。切换助理后对新选择重复检查。请不要通过紧急连按或模拟紧急呼叫来测试。

## 构建与测试

核心代码只有 Android SDK、Java 和 Python 标准库依赖。构建脚本支持 macOS / Linux 上的 Bash。安装 JDK 17、Python 3.9+、Android SDK Platform 36 与 Build-Tools 36.0.0。

```sh
export ANDROID_SDK_ROOT=/path/to/Android/sdk
./tools/test.sh
./tools/build.sh
```

未提供密钥时生成 `build/AssistKeep-unsigned.apk`，不可直接安装。[签名、校验和归档](docs/Release.md)有完整命令。CLI 本身无需编译。

| 目录 | 用途 |
| --- | --- |
| `app/` | 状态页、开机与本应用更新接收器、快捷设置磁贴、设置写入保护 |
| `tools/` | ADB 复查与修复、构建、测试、源码归档 |
| `tests/` | 模拟设备和策略测试，不连接真实手机 |
| `docs/` | 测试边界、恢复、英文说明与发布指南 |

[MIT License](LICENSE)。独立社区项目，与手机厂商及各助理提供商没有隶属关系。
