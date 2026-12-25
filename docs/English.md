# AssistKeep

[简体中文](../README.md) · English

You picked a default assistant in Android Settings, but holding the power button still opens the phone’s built-in assistant. Sometimes the shortcut works until you lock and unlock the phone.

AssistKeep helps the power button follow your Android default. To switch assistants later, change your selection in Settings.

[**Download the APK**](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.apk) · [Download the source and desktop tools](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.zip)

## Set up on your phone

Select a compatible assistant in Android Settings. Lock and unlock the phone, then hold the power button. If the shortcut already works, you can stop here.

On supported HONOR and OPPO phones, you can finish setup without a computer or root access. Installing the APK alone leaves your shortcuts unchanged. The app interface is in Chinese.

1. Install the APK. Edit Quick Settings and add **长按助理检查** (Assistant check). Tap the tile to open the panel. There is no launcher icon.
2. If the panel says **配置正常** (Configured), try holding the power button. To switch apps, tap **更换默认助理** (Change default assistant). The panel refreshes when you return.
3. If a setting needs attention, follow the action shown for your phone. On HONOR, review the effects of disabling YOYO before you confirm. If YOYO is already disabled, you can restore the shortcut or sync the voice service separately. On OPPO, tap **查看长按转接状态** (View relay status) to check whether the helper is running before starting or stopping it.

If prompted, start [Shizuku in ADB mode](https://shizuku.rikka.app/guide/setup/) and grant access. Granting access alone leaves the shortcut unchanged. AssistKeep only displays the Wireless debugging status. It has no pairing screen and requires no network permission.

On HONOR, **自动恢复长按设置** (Automatically restore the shortcut) runs after a reboot or an AssistKeep update. When enabled, it tries to restore the shortcut and voice service to match your current assistant. When off, it checks settings and can notify you of changes. It never chooses an assistant or automatically disables YOYO. Turning it off leaves the system settings permission in place.

## Compatibility

- **HONOR** — On supported versions, you can choose to disable YOYO for the primary user. Some voice, translation and AI key features may stop working. If a system update restores YOYO, repeat setup.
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
