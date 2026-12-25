# AssistKeep

[简体中文](../README.md) · English

On some Android phones, holding the power button opens the built-in assistant even after you choose ChatGPT or Claude as your default. On others, the shortcut works until you lock and unlock the phone.

AssistKeep checks which voice service Android is using and whether the power button has a separate shortcut. On supported phones, you can set the button to open whichever assistant you choose in Android Settings. No root access is required.

AssistKeep supports HONOR, Xiaomi, Redmi, POCO, OPPO, vivo, and iQOO. Available features vary by model and software version.

## Downloads

**You need a computer to change the power button shortcut.** Installing the Android app alone leaves the shortcut unchanged.

| Download | What it does |
| --- | --- |
| [Command-line tool and source code](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.zip) | Check, change, or restore the shortcut from a computer. You can run the tool straight from the extracted folder. |
| [Android app](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.apk) | View your settings and switch assistants on Android 13 or later. Required for the ColorOS helper. |

The app and command-line messages are in Simplified Chinese. The command names below match the ones shown in the terminal.

## Set up the power button

### 1. Choose an assistant

Open Android Settings, search for **Digital assistant**, and select the app you want to use.

With the phone unlocked, press and hold the power button. Dismiss the assistant, lock and unlock the phone, then try again. If your chosen assistant opens both times, you're done.

### 2. Check the shortcut from a computer

1. Install [Python 3.9 or later](https://www.python.org/downloads/) and [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools). Make sure you can run `adb version` in a terminal.
2. Enable **USB debugging** in Developer options. Connect your unlocked phone with a USB data cable and approve the connection on the phone. You can also use [wireless debugging](https://developer.android.com/tools/adb#connect-to-a-device-over-wi-fi).
3. Extract `AssistKeep.zip` and open a terminal in the folder containing `README.md` and `tools`. Run the following command to check the connection.

```sh
adb devices
```

If you see `unauthorized`, unlock the phone and approve the USB debugging prompt. Once the status changes to `device`, run the check below. On Windows, you can replace `python3` with `py`.

```sh
python3 tools/assistkeep.py check
```

This command reads your settings without changing them. It checks your selected assistant, the active voice service, and the power button shortcut.

### 3. Follow the recommendation for your phone

Use only the option suggested by `check`. If no command is suggested, reselect your assistant in Android Settings and check the phone's power button or gesture settings.

<details>
<summary><strong>repair</strong> · Restore the default assistant shortcut on HONOR</summary>

Save the original values printed by `check` and make sure you have another way to open the power menu. The repair disables YOYO for the primary user. This can affect voice commands, translation, and the AI key. YOYO may stay disabled even if a later step fails.

```sh
python3 tools/assistkeep.py repair --apply
```

To undo the change, turn off automatic repair in the app if enabled. Use only the commands that match the original values you saved.

| Original value | Restore command |
| --- | --- |
| YOYO was in its default state (`0`) | `adb shell pm default-state --user 0 com.hihonor.magicvoice` |
| YOYO was enabled (`1`) | `adb shell pm enable --user 0 com.hihonor.magicvoice` |
| YOYO shortcut was `power` | `adb shell settings --user 0 put secure invoke_hivoice_keypress_type power` |
| YOYO shortcut was unset (`null`) | `adb shell settings --user 0 delete secure invoke_hivoice_keypress_type` |
| Long press was `4` | `adb shell settings put global power_button_long_press 4` |
| Long press was unset (`null`) | `adb shell settings delete global power_button_long_press` |

If YOYO was already disabled (`3`), leave it disabled. If you didn't save the original values, use the phone's settings to choose your preferred shortcut.

</details>

<details>
<summary><strong>oppo-start</strong> · Open your chosen assistant instead of Xiaobu on ColorOS</summary>

Install the APK from the same release as the command-line tool. Dismiss any open assistant window, then run this command.

```sh
python3 tools/assistkeep.py oppo-start --apply
```

This saves the original shortcut in `../assistkeep-oppo.json` and turns off Xiaobu's power button shortcut. Xiaobu stays installed. A local helper runs under the ADB shell account and listens for the system's power button long-press event. It asks Android to show the selected assistant only while the phone is unlocked.

Keep the backup. **Restart the helper from your computer after each reboot.** To stop it and restore the original shortcut, run the following command from the same folder before updating or uninstalling the app.

```sh
python3 tools/assistkeep.py oppo-stop --apply
```

</details>

<details>
<summary><strong>try-power</strong> · Test Android's standard power button shortcut</summary>

This changes the shortcut for all users on the phone. First confirm that you can open the power menu another way.

```sh
python3 tools/assistkeep.py try-power --apply --backup ../assistkeep-power.json
```

Type `MENU` to begin. Test the shortcut twice, locking and unlocking the phone between attempts. Type `KEEP` only if the assistant opens both times and you can still reach the power menu. Press Enter instead to restore the previous setting.

To undo the change later, use the same phone, firmware, and backup file.

```sh
python3 tools/assistkeep.py restore-power --apply --backup ../assistkeep-power.json
```

</details>

After making a change, repeat the two checks in step 1. Uninstalling the APK does not restore the original shortcut.

## Open the app or switch assistants

AssistKeep has no launcher icon. Swipe down to open Quick Settings, tap **Edit**, and add the assistant shortcut tile. If you can't find the tile, connect your phone and open the app from the extracted folder.

```sh
python3 tools/assistkeep.py panel
```

To switch assistants, choose a different app under **Digital assistant** in Android Settings. If you select **None**, AssistKeep won't switch back to your previous assistant.

## Build the APK from source

Skip this section if you downloaded the signed APK. On macOS or Linux, install JDK 17, Android SDK Platform 36, and Android SDK Build-Tools 36.0.0. From the project root, run the following commands with your local SDK path.

```sh
export ANDROID_SDK_ROOT=/path/to/Android/sdk
./tools/build.sh
```

The build produces `build/AssistKeep-unsigned.apk`. [Sign the APK](https://developer.android.com/tools/apksigner) before installing it.

[Releases](https://github.com/zaoyichi-wq/AssistKeep/releases) · [Report an issue](https://github.com/zaoyichi-wq/AssistKeep/issues) · [MIT license](../LICENSE)
