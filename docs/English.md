# AssistKeep

[中文说明](../README.md) · [Security](../SECURITY.md) · [Release guide](Release.md)

AssistKeep helps the power button follow the digital assistant you select in Android on a tested HONOR phone. The ADB companion can disable the preinstalled YOYO assistant for the primary user while keeping its data. It never writes the assistant role or chooses a provider for you. The optional Android app checks the configuration on boot, after its own update, and on demand.

**Verified baseline** — HONOR Magic8 Pro BKQ-AN10, MagicOS 11, Android 17 (API 37), user 0. This is a device-specific workaround with provider-independent selection. Other models and future firmware are unverified. Disabling YOYO can affect its voice features, AI button shortcuts and translation.

## Experimental support for Xiaomi, OPPO and vivo

Version 1.1.0 includes Xiaomi, Redmi, POCO, OPPO, vivo and iQOO manufacturer profiles. We have **no hardware validation** on these phones. Huawei and other vendors are outside this scope. A vendor shortcut can override Android even when the selected assistant is bound. See [vendor evidence and limitations](Brands.md).

Choose a digital assistant in Android settings. Look for a system assistant option under power button gestures. Authorize your own computer using ADB and use Python 3.9+ from the repository root. The optional APK provides read-only guidance on these devices. Skip all permission grants below.

```sh
python3 tools/assistkeep.py check
python3 tools/assistkeep.py report
python3 tools/assistkeep.py observe
python3 tools/assistkeep.py verify-switch
```

The report includes only categorical fields. Inspect it before sharing. Observe watches for two visible sessions, with a dismissal and a 15 second gap. Lock and unlock between attempts. A visible session cannot establish how it was triggered. Verify-switch repeats this test while you manually switch to a second provider and back. The tool leaves your choice as you set it.

On eligible API 33–37 devices only, `try-power --apply --backup ../assistkeep-power.json` offers an opt-in trial of the global power setting. It affects **all users**. No vendor package or private setting is changed. Use only on your own device if you have physically verified a separate way to open the power menu. Type `MENU` to proceed. Confirm both presses and the alternate menu before typing `KEEP`. Other inputs or failed checks trigger a rollback attempt.

If disconnected or interrupted, reconnect to the same device and firmware and run `python3 tools/assistkeep.py restore-power --apply --backup ../assistkeep-power.json`. Keep the original backup private. Do not reuse it across updates. No automatic repair runs on these brands.

## HONOR setup

Authorize your own computer using [Android Platform-Tools](https://developer.android.com/tools/adb). Choose a trusted default digital assistant in Android settings. Save the initial settings described in [Recovery](Recovery.md). Python 3.9+ is sufficient for the desktop tool.

```sh
python3 tools/assistkeep.py check
python3 tools/assistkeep.py list
python3 tools/assistkeep.py repair --apply
```

Use `-s DEVICE` before the subcommand to select one transport. The check returns 0 for a matching configuration, 2 if review is needed, and 1 for a runtime error. Use `disable-yoyo --apply` to disable only YOYO. Repair also disables YOYO **before** checking the assistant. When no compatible service is selected, this leaves YOYO disabled and makes no further changes.

An eligible component must match the current selection and register as an enabled, exported VoiceInteractionService with the BIND_VOICE_INTERACTION permission. The desktop tool also checks the Android role and runtime binding. The app checks the component metadata. This verifies eligibility, not the authenticity of an app publisher. Install providers from sources you trust. Activity-only assistants and ambiguous selections are left alone.

## Optional Android app on HONOR

Build with JDK 17 and Android SDK 36. Use `./tools/test.sh` and `./tools/build.sh`. Without signing inputs, the build produces an unsigned APK. See [signing instructions](Release.md).

```sh
adb install -r --user 0 AssistKeep.apk
adb shell pm grant --user 0 dev.assistkeep.guard android.permission.POST_NOTIFICATIONS
python3 tools/assistkeep.py panel
```

Launch the panel once. Enable startup for this app in the phone's launch manager. There is no launcher entry. Use the optional Quick Settings tile, the panel command or a notification to open the status page. Android settings allow you to stop and remove the app. The interface and CLI output are in Simplified Chinese.

After source review, the owner may optionally grant the broad WRITE_SECURE_SETTINGS permission to repair the three settings described in [Security](../SECURITY.md).

```sh
adb shell pm grant --user 0 dev.assistkeep.guard android.permission.WRITE_SECURE_SETTINGS
```

Automatic setting repair is on by default when this permission is granted. Turn it off in the panel or revoke the permission with `pm revoke`. The APK has no internet permission. It does not run a polling service or require a permanent ADB connection.

**OTA limits** — A system update may restore YOYO, revoke permissions, change setting semantics, or suppress boot delivery. An ordinary APK cannot disable another application. If YOYO returns, recheck with ADB and explicitly reapply. New Android API levels require validation before writing assistant settings. No full OTA test has been performed.

To remove the helper, use Android app settings. Removing it leaves YOYO and button settings unchanged. Follow [Recovery](Recovery.md) if you want to re-enable YOYO.

Independent MIT-licensed project. No affiliation with device manufacturers or assistant providers.
