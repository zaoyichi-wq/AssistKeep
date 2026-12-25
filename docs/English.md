# AssistKeep

You choose ChatGPT as your default assistant. The power button opens it once. After you lock and unlock the phone, the built-in assistant is back.

Some phones reset the voice service. Others give the power button its own shortcut. AssistKeep checks both so the button can follow the assistant you choose in Android. Switch to another compatible app, such as Claude, in system settings. No root or permanent computer connection is required.

[**Download APK**](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.apk) · [**Source and computer tool**](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.zip) · [Releases](https://github.com/zaoyichi-wq/AssistKeep/releases) · [中文](../README.md)

**Supported brands** include HONOR, Xiaomi, Redmi, POCO, OPPO, vivo and iQOO. Available actions depend on the phone and its software.

## Get started

1. Search for “Digital assistant” in Android settings and select your app. Hold the power button, lock and unlock your phone, then try again.
2. If the built-in assistant returns, use the computer tool below. It checks the shortcut and suggests available actions. The initial adjustment requires a computer.
3. To check settings on your phone, install the APK and add **长按助理检查** to Quick Settings. It has no launcher icon. The app and terminal messages are in Simplified Chinese.

## Run the computer tool

Extract `AssistKeep.zip`. Install [Python 3.9+](https://www.python.org/downloads/) and [Android Platform-Tools](https://developer.android.com/tools/releases/platform-tools). Connect your phone via [USB or wireless debugging](https://developer.android.com/tools/adb). Open a terminal in the extracted folder. On Windows you can use `py` in place of `python3`.

```sh
python3 tools/assistkeep.py check
```

This command is read-only. If offered `repair`, save the original values first. Repair disables YOYO for the main user and can affect voice, translation and AI key features, even if the shortcut fails to update. The separate `try-power` option affects the whole device. Confirm another way to reach the power menu and keep your backup before trying it. See [recovery instructions](Recovery.md).

## When ColorOS opens Xiaobu

If the check suggests `oppo-start`, install the matching APK. Run `python3 tools/assistkeep.py oppo-start --apply` to save your original shortcut and turn off Xiaobu's power button trigger. A local ADB shell helper filters the system's long-press event and asks Android to show the selected assistant while the device is unlocked. You can change assistants in Android settings, or pause responses from the phone panel.

The helper exits on reboot. Use the same command to start it again. Run `python3 tools/assistkeep.py oppo-stop --apply` from the original directory to stop it and restore the shortcut. Keep `../assistkeep-oppo.json` private. Stop before updating or uninstalling. See the [ColorOS guide](OPPO.md).

## Build the APK

On macOS or Linux, install JDK 17, Android SDK Platform 36 and Build-Tools 36.0.0. Replace the path below with your SDK directory.

```sh
export ANDROID_SDK_ROOT=/path/to/Android/sdk
./tools/build.sh
```

The output is `build/AssistKeep-unsigned.apk`. [Sign it](Release.md) before installing, or use the signed release above.

[Phone panel](Panel.md) · [Compatibility](Compatibility.md) · [Permissions](../SECURITY.md) · [License](../LICENSE)
