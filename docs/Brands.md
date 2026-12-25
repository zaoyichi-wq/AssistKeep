# 小米、OPPO、vivo 怎么检查

这几家还没有本项目的真机测试记录。先用手机自己的设置，**不用停用小爱、小布或蓝心小V**。如果长按已经能跟随你选的助理，到这里就可以了。

## 先看手机设置

| 手机 | 在设置中搜索 | 注意 |
| --- | --- | --- |
| 小米、Redmi、POCO | 快捷手势、长按电源键 | 只看到小爱或指定搜索时，不能确定它会跟随默认助理 |
| OPPO | 长按电源键、小布唤醒 | 部分国行机型会直接打开小布。PJZ110 只开放检查 |
| vivo、iQOO | 按键唤醒、长按电源键 | 确认改的是电源键，别把独立 AI 键当成电源键 |

1. 在默认应用里选好你想用的数字助理。若按键菜单也能选「系统默认数字助理」，优先选它。先记住原设置和关机菜单入口。
2. 解锁后长按一次。收起浮层，息屏再解锁，等 15 秒后再试。两次都要看实际出现的应用。
3. 如果仍然打开原厂助手，再用电脑检查。手机[检查面板](Panel.md)可选，这几家无需额外授权。

## 电脑能帮我确认什么？

按[连接指南](Start.md)打开终端。下面的命令都只读，按需要选一条即可。

| 想做什么 | 在电脑上运行 |
| --- | --- |
| 对照系统选择、正在运行的助理和长按设置 | `python3 tools/assistkeep.py check` |
| 实测两次长按 | `python3 tools/assistkeep.py observe` |
| 自己换一个助理，再切回来，各测两次 | `python3 tools/assistkeep.py verify-switch` |
| 生成一份可预览的机型反馈报告 | `python3 tools/assistkeep.py report` |

观察前先收起所有助理窗口。按终端提示长按，等电脑检测到浮层后再收起。每次等候最长 45 秒，两轮间隔 15 秒。只用实体键唤起，避免语音或手势干扰。电脑只能看到会话变化，浮层是不是你要的应用还需自己核对。切换中断后，手机保留最后一次选择。

## 如果系统设置里没有合适的选项

只有 `check` 显示可以试用，才考虑下面的步骤。厂商可能拦截电源键，试用并不保证成功。

> **试用会改变整台手机的长按行为，影响所有用户。** 先亲自确认有其他可靠方法打开关机菜单。没有备用入口就不要继续。不要连续按电源键测试。

```sh
python3 tools/assistkeep.py try-power --apply --backup ../assistkeep-power.json
```

1. 实测备用关机菜单并退出后，输入 `MENU`。工具会先在上一级目录创建备份，再试改一项全局设置。已有同名文件时会停止。
2. 按提示测试两次。确认都是选中的助理、备用关机入口仍正常，才输入 `KEEP` 保留。按回车放弃或检查失败时会尝试恢复。
3. **断线、关机或强制退出可能阻止恢复。** 重新连接同一部手机，在原文件夹里运行下面两行。不要把备份文件发给别人。

```sh
python3 tools/assistkeep.py restore-power --apply --backup ../assistkeep-power.json
python3 tools/assistkeep.py check
```

如果已经升级系统或更换手机，别用旧备份。请回到手机的长按菜单手动核对。卸载 APK 不会恢复电脑改过的设置。

<details>
<summary>试用具体改了什么？</summary>

只改 `global power_button_long_press`，将它临时设为 5。原键不存在时，恢复会删除该键。工具不会替换助理、改厂商专用开关或停用应用。

试用要求主用户 0、Android 13–17、已绑定当前所选的兼容服务、没有显示中的会话、没有发现已知冲突。还要求原策略为菜单或语音入口，原值对应 1、4 或未设置，并能确认备用关机入口。小米若存在独立快捷动作或读不到该项，工具就不试写。

恢复时会核对设备、系统构建和当前值。如果你后来手动选择了相同的值 5，工具无法判断来源，只有确实要恢复时才使用备份。这几个品牌没有开机自动修复。

</details>

<details>
<summary>为什么同一个 Android 版本，按键行为会不同？</summary>

[Android 的电源键实现](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android16-qpr2-release/services/core/java/com/android/server/policy/PhoneWindowManager.java)将电源菜单、语音入口和默认助理分为不同操作。厂商可以在这些操作之前处理按键。

- 小米的[海外帮助](https://www.mi.com/global/support/faq/details/KA-728047/)说明了数字助理快捷手势。[国行小米 14 社区记录](https://github.com/beav0team/hyperos-gemini-power-button/blob/main/README.md)在 HyperOS 3 发现独立设置 `system long_press_power_key`。
- OPPO 的[国行 Find N5](https://www.oppo.com/cn/smartphones/series-find-n/find-n5/)介绍小布入口，[海外支持页](https://support.oppo.com/my/answer/?aid=neu3591)则介绍 Google 助理。[PJZ110 社区记录](https://github.com/Andrea-lyz/ColorOS-Assistant-Restore/blob/main/docs/technical-notes.zh.md)显示，即使默认助理已经生效，长按也可能调用厂商服务。
- vivo 的[Jovi 帮助](https://aikefu.vivo.com.cn/imgtextdata/ssr/imagetext/77778e44-1b97-11ee-ae9b-429743e92acb)、[蓝心小V 社区示例](https://bbs.vivo.com.cn/newbbs/thread/38877772)和[海外手册](https://asia-exstatic-vivofs.vivo.com/PSee2l50xoirPK7y/1727431071157/fb56ca15e5ae5423a2189aeb59ec6359.pdf#page=90)展示了不同的唤醒方式。

资料只说明相应机型或地区的行为。工具按厂商字段识别，不会把 OPLUS 一律当作 OPPO。更多技术说明见[兼容性记录](Compatibility.md)。

</details>

如愿分享测试结果，请先检查报告内容，再用[机型反馈表](https://github.com/zaoyichi-wq/AssistKeep/issues/new?template=compatibility.yml)记录两次实际看到的应用。没测试的项目写「未测」。
