# AssistKeep

[中文图文指南](../README.md) · [Download the computer tool](https://github.com/zaoyichi-wq/AssistKeep/releases/download/v1.1.1/AssistKeep-v1.1.1-source.zip) · [Optional Android app](https://github.com/zaoyichi-wq/AssistKeep/releases/download/v1.1.1/AssistKeep-v1.1.1.apk)

Already chose an assistant in Android, but holding the power button still brings up the factory assistant? AssistKeep can check which service Android is using. On a supported HONOR phone it can disable YOYO for the main user and restore the shortcut.

**Start with the computer tool.** No root access is required. Installing the APK alone cannot disable YOYO. The app and command line display messages in Simplified Chinese.

| Phone | What to expect |
| --- | --- |
| HONOR Magic8 Pro, Chinese BKQ-AN10, MagicOS 11, Android 17 | Tested on one phone with ChatGPT. The shortcut also worked after locking and unlocking. |
| Xiaomi, Redmi, POCO, OPPO, vivo and iQOO | Experimental checks and a guarded trial on eligible devices. No hardware tests on these brands. |
| Other devices | No repair support. |

## Start here

1. Choose a trusted digital assistant in Android settings. Test the power button, dismiss the assistant, lock and unlock, then try again after 15 seconds. If both attempts work, you're done.
2. Install [Python 3.9 or later](https://www.python.org/downloads/) and [Android Platform-Tools](https://developer.android.com/tools/releases/platform-tools). Connect your own phone over [USB or wireless debugging](https://developer.android.com/tools/adb). Only authorize a computer you trust.
3. Extract the computer tool. In the folder containing `README.md`, open a terminal and run the following. On Windows, replace `python3` with `py` if needed.

```sh
adb devices
python3 tools/assistkeep.py check
```

The check is read-only. Use `-s DEVICE` before the command if more than one device is connected. Exit code 0 means the configuration matches, 2 means review is needed and 1 indicates an error or interruption. The physical button can still be intercepted.

## HONOR Magic8 Pro only

If a repair is needed, save the original values shown by `check` and verify another way to open the power menu. The next command **disables YOYO first**, even if later steps fail. This can affect voice, AI button and translation features. The package and data stay installed. The power setting applies across users.

```sh
python3 tools/assistkeep.py repair --apply
```

Repeat the two physical tests. You can turn debugging off afterwards. Use Android settings to switch providers. AssistKeep never picks one for you. If you only want to disable YOYO, use `disable-yoyo --apply` instead of `repair --apply`.

To restore YOYO, use `adb shell pm default-state --user 0 com.hihonor.magicvoice` if its original state was 0, or `adb shell pm enable --user 0 com.hihonor.magicvoice` if it was 1. For other settings, match each original value in the [recovery table](Recovery.md). Do not copy settings from another phone.

## Other supported brands

Check the phone's own power button menu first. Use `observe` to watch for two assistant sessions, `verify-switch` to test a manual switch and return, or `report` to preview a limited diagnostic summary. The tool cannot tell which physical input triggered a session.

Only consider `try-power --apply --backup ../assistkeep-power.json` when eligible and after physically confirming an alternate way to open the power menu. This changes one global setting for **all users**. Type `MENU` to start. Confirm both presses and the alternate menu before typing `KEEP`. Other responses and failed checks trigger a rollback attempt.

If interrupted or disconnected, reconnect to the same phone and firmware and run `python3 tools/assistkeep.py restore-power --apply --backup ../assistkeep-power.json`. Keep the original backup private. Firmware may override the shortcut. There is no background repair on these brands.

## Optional phone panel

Install the APK, edit Quick Settings and add the tile labelled **长按助理检查**. There is no launcher icon. You can also run `python3 tools/assistkeep.py panel`.

On supported HONOR phones, allow startup and notifications for checks after boot or an app update. The optional [settings permission](../SECURITY.md) enables limited automatic repair. It cannot disable a reactivated YOYO. No full system update has been tested. Uninstalling the panel leaves phone settings unchanged.

[Build from source](Release.md) · [Test coverage](Compatibility.md) · [License](../LICENSE)
