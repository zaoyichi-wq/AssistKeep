# 让电源键跟随默认助理

选好了数字助理，长按还是小布？有些 ColorOS 手机会先把按键交给小布，关掉唤醒开关以后，长按又没了反应。

AssistKeep 可以把这次长按交回 Android。**保留小布，不改你选的助理。** 只在已解锁时响应。支持范围见[兼容性](Compatibility.md)。

## 在手机上操作

按[手机设置指南](Panel.md)授权 Shizuku，检查连接后点「启用长按唤醒」。想恢复时，在同一页点「停止并恢复原按键」。同一轮启动和停止请使用同一种工具，电脑和手机各自保存原值。

## 使用电脑工具

1. 在手机设置里搜索「数字助理」，选一个支持助理浮层的应用。若选项不好找，打开[手机面板](Panel.md)，点「选择系统数字助理」。
2. 在手机安装 [AssistKeep.apk](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.apk)。在控制中心添加「长按助理检查」，它没有桌面图标。
3. 下载同一版本的 [AssistKeep.zip](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.zip)，解压后按[连接指南](Start.md)连接电脑。在项目文件夹里运行下方命令。Windows 可以把 `python3` 换成 `py`。

```sh
python3 tools/assistkeep.py check
```

**看到 `oppo-start` 提示后**，收起助理浮层，确认你愿意用本机辅助程序转接长按，再运行下面这行。它会备份小布的按键开关，把这个开关关闭，并让手机接收系统的长按事件。点击[权限说明](../SECURITY.md)了解它会读什么。

```sh
python3 tools/assistkeep.py oppo-start --apply
```

解锁后长按一次，收起浮层。再息屏、解锁，试第二次。成功后可拔线，再试一次。保留项目上一级目录的 `assistkeep-oppo.json`，恢复时会用到。

## 日常怎么用

| 想做什么 | 操作 |
| --- | --- |
| 切换助理 | 点面板的「选择系统数字助理」，在系统里选好。选「无」或不支持的应用，长按不会改用上次的助理 |
| 暂时不想弹出 | 关闭面板的「允许长按唤起助理」。重新打开即可恢复响应。暂停期间本地辅助程序仍在运行 |
| 手机重启后继续用 | 手机上点「启用长按唤醒」。电脑用户在原目录运行 `oppo-start --apply`。重启会结束辅助程序，小布的按键开关可能仍然关闭 |
| 换手机或升级系统 | 先在旧版本停止并还原。更新后再用 `check` 检查，不要复用不同手机或系统版本的备份 |

## 停止并恢复原按键

在启动时使用的文件夹中运行下面两行。原来长按唤醒小布的手机会恢复小布。原来已经关闭的仍保持关闭。Android 默认数字助理保持你现在的选择。

```sh
python3 tools/assistkeep.py oppo-stop --apply
python3 tools/assistkeep.py check
```

- 如果想在卸载或更新 APK 前恢复按键，先执行上面的停止命令。关掉调试、暂停响应或卸载 APK 都不会自动还原按键。
- 如果提示备份缺失或版本不匹配，请在手机设置中搜索「小布唤醒」或「长按电源键」，按需恢复。停止程序不依赖备份，自动还原需要原始备份。
- 多台手机请分别保存备份。可在启动和停止命令末尾都加上 `--backup ../assistkeep-oppo-2.json`。
- 如果长按没反应，先看 `check` 中的「本地辅助程序」及面板开关。系统可能限制事件输出或结束进程。仍无效时请停止并还原。

[返回首页](../README.md) · [其他按键设置](Brands.md) · [实现与权限](../SECURITY.md)
