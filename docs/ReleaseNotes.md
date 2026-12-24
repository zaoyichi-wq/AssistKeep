# AssistKeep v1.0.0

荣耀 Magic8 Pro 长按电源键跟随系统数字助理。保留当前选择，不固定应用，不保存上一次的提供商。

- 电脑端用 ADB 检查实际绑定，支持单独停用 YOYO、按需修复以及列出兼容语音服务。
- 手机端提供无桌面启动入口的状态面板、可选快捷设置磁贴和异常通知。开机及工具更新时，按权限和兼容性检查配置。
- 基线为国行 BKQ-AN10、MagicOS 11、Android 17 主用户。其他设备不默认开放写入。
- 停用 YOYO 可能影响部分语音、翻译或 AI 键功能。普通 APK 无法独立重新停用其他应用，系统升级若恢复 YOYO 需用 ADB 处理。未执行完整 OTA 测试。

## 下载与验证

- `AssistKeep-v1.0.0.apk` 为可选手机工具。请核对 SHA256SUMS 与签名证书指纹。
- `AssistKeep-v1.0.0-source.zip` 为源码、ADB 工具、测试及文档。
- `SHA256SUMS` 包含上述两个附件的 SHA-256。

签名证书 SHA-256 为 `21abbdf009ca6f19a03e2f3ce6ef2f61a35b8f8380cfbe97d7cf9e9ffed8ecb7`。请阅读仓库 README 中的初始激活、可选授权与撤销步骤。
