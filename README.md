![AssistKeep · 长按电源键，唤起你选的助理](docs/images/assistkeep.svg)

[**下载电脑工具**](https://github.com/zaoyichi-wq/AssistKeep/releases/download/v1.1.1/AssistKeep-v1.1.1-source.zip)　·　[手机 APK（可选）](https://github.com/zaoyichi-wq/AssistKeep/releases/download/v1.1.1/AssistKeep-v1.1.1.apk)　·　[恢复原设置](docs/Recovery.md)　·　[English](docs/English.md)

在系统里选了 ChatGPT，长按电源键却还是 YOYO？AssistKeep 能检查原因，让支持的荣耀手机按你的选择唤起助理。以后想换成 Claude 等兼容应用，直接在系统设置里切换。

**第一次修复需要电脑。** 不用 Root，改好后可以断开电脑。只装 APK 无法停用 YOYO。

## 我的手机能用吗？

| 手机 | 可以做什么 |
| --- | --- |
| 国行荣耀 Magic8 Pro，BKQ-AN10，MagicOS 11 / Android 17 | 已在真机验证长按和息屏解锁。按下方步骤操作 |
| 小米、Redmi、POCO、OPPO、vivo、iQOO | [实验性检查与试用](docs/Brands.md)。尚未真机验证，不停用原厂助手 |
| 华为、其他型号或系统 | 暂不支持修复 |

## 第一步　在手机里选好助理

打开系统「设置」，搜索 **数字助理**，选择你想用的应用。下图是操作示意，实际列表取决于手机和已安装的应用。

![搜索数字助理，点开默认数字助理，在列表中选中想用的应用](docs/images/choose.svg)

解锁后长按电源键，看到浮层就松手。收起浮层，息屏再解锁，等 15 秒再试一次。**两次都正常就不用继续了。**

## 第二步　用电脑检查

下载上方的电脑工具 ZIP 并解压。需要 Python 3.9 或更高版本，以及 Android 调试工具 ADB。第一次用请看 [用数据线或无线调试连接手机](docs/Start.md)。

在解压后的文件夹里打开终端，运行下面这行。它只检查，不改手机。Windows 可把 `python3` 换成 `py`。

```sh
python3 tools/assistkeep.py check
```

- **配置与系统绑定一致**　再试两次实体键，正常就不用改。
- **请先选择助理**　回到手机设置检查选择。工具不会替你指定应用。
- **显示原值和修复提示**　记下这一行，再看第三步。
- **小米、OPPO、vivo 系列**　转到[对应品牌的步骤](docs/Brands.md)，跳过下方荣耀命令。

## 第三步　修复长按（仅荣耀 Magic8 Pro）

确认已记下[恢复原设置](docs/Recovery.md)需要的原值、选好兼容助理，并知道怎样打开关机菜单，再执行下面这行。

> **这会先停用主用户的 YOYO。** 应用和数据会保留，但 YOYO 语音、部分 AI 键和翻译功能可能不可用。即使后面的按键修复失败，YOYO 也可能已停用。

```sh
python3 tools/assistkeep.py repair --apply
```

再按第一步的方法试两次。确认成功后可以关闭调试。普通重启后原设置通常会保留，系统升级后建议再检查一次。

## 装了 APK，在哪里打开？

它没有桌面启动图标。下拉控制中心，点「编辑」，添加 **长按助理检查**，以后点这个开关就能查看状态。下图以荣耀为例。

![在控制中心添加长按助理检查，点击后查看 YOYO 和默认数字助理的状态](docs/images/panel.svg)

找不到开关，或想在荣耀上开启升级提醒？看[手机面板使用说明](docs/Panel.md)。系统升级如果重新启用了 YOYO，仍需要电脑处理。

[常见问题与撤销](docs/Recovery.md) · [兼容性记录](docs/Compatibility.md) · [权限和隐私](SECURITY.md) · [反馈机型](https://github.com/zaoyichi-wq/AssistKeep/issues/new?template=compatibility.yml) · [构建和测试](docs/Release.md) · [MIT 许可](LICENSE)

独立开源项目，与手机厂商及助理提供商无隶属关系。
