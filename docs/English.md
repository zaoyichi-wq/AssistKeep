# AssistKeep

[简体中文](../README.md) · English

You picked a default assistant in Android Settings, but holding the power button still opens the phone’s built-in assistant. Sometimes the shortcut works until you lock and unlock the phone.

AssistKeep helps the power button follow your Android default. To switch assistants later, change your selection in Settings.

[**Download the APK**](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.apk) · [Download the source and desktop tools](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.zip)

## Set up on your phone

Select a compatible assistant in Android Settings. Lock and unlock the phone, then hold the power button. If the shortcut already works, you can stop here.

On supported HONOR and OPPO phones, you can finish setup without a computer or root access. Installing the APK alone leaves your shortcuts unchanged. The app interface is in Chinese.

1. Start [Shizuku in ADB mode](https://shizuku.rikka.app/guide/setup/). Confirm that the service is running.
2. Install the AssistKeep APK. Edit Quick Settings and add **长按助理检查** (Assistant check). There is no launcher icon.
3. Tap the tile, then **在手机上设置** (Set up on this phone). Tap **授权 Shizuku** and grant access. AssistKeep checks the connection automatically.
4. Verify the assistant name, tap **启用长按唤醒** (Enable long press) and confirm. Test the button while unlocked.

AssistKeep only displays the Wireless debugging status. It has no pairing screen and requires no network permission. If you prefer to skip Shizuku, use the desktop tools below.

## Compatibility

- **HONOR** — On supported versions, setup disables YOYO for the primary user. Some voice, translation and AI key features may stop working. If a system update restores YOYO, repeat setup.
- **OPPO** — On supported ColorOS versions, the local helper handles long presses while unlocked. Start it again after a reboot. Use the same tool to stop it and restore your previous shortcut.
- **Xiaomi, Redmi, POCO, vivo, iQOO and other OPPO models** — Check shortcut settings. Some phones also support a reversible desktop trial.

Android 13 or later is required. Features depend on the [model and OS version](Compatibility.md). Uninstalling the app does not restore system settings.

## Desktop tools and builds

Extract the ZIP. Install Python 3.9 or newer and Android Platform Tools. Authorize your phone, then run `python3 tools/assistkeep.py check` from the extracted folder. This command only reads settings.

To build on macOS or Linux, install JDK 17, Python 3.9+, curl, Android SDK Platform 36 and Build-Tools 36.0.0.

```sh
export ANDROID_SDK_ROOT=/path/to/Android/sdk
./tools/test.sh
./tools/build.sh
```

The first build downloads checksum-pinned dependencies. Sign `build/AssistKeep-unsigned.apk` before installing it. See the [build guide](Release.md) and [third-party notices](../NOTICE.txt).
