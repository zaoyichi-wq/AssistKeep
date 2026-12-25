# 维护者发布指南

源代码、签名 APK 和签名私钥分开管理。GitHub 仓库只存项目源文件，Release 附件存已签名的 APK、源码归档与散列清单。私钥和口令只留在受控的本地存储，另做加密备份。

## 我只想确认下载的文件

把 `SHA256SUMS`、电脑工具 ZIP 和手机 APK 放在同一个目录。在该目录打开终端。

- macOS 用 `shasum -a 256 -c SHA256SUMS`。
- Linux 用 `sha256sum -c SHA256SUMS`。
- Windows PowerShell 用 `Get-FileHash -Algorithm SHA256 -Path *.apk,*.zip`，对照 `SHA256SUMS` 内同名文件的值，大小写不影响比较。

如果只下载了其中一个附件，只核对相应的那一行。值不匹配就不要安装，回到[项目发布页](https://github.com/zaoyichi-wq/AssistKeep/releases)重新下载。

## 1. 准备构建环境

在项目根目录执行。需要 Bash、Python 3.9+、JDK 17、Android SDK Platform 36 与 Build-Tools 36.0.0。可使用 Android Studio 的 SDK Manager 安装。

```sh
export ANDROID_SDK_ROOT=/path/to/Android/sdk
./tools/test.sh
./tools/build.sh
```

也可分别提供 `ANDROID_JAR` 和 `BUILD_TOOLS`。后者应包含 aapt2、zipalign、lib/d8.jar 和 lib/apksigner.jar。无密钥模式只输出未签名 APK。系统中需有 JDK 的 java 和 javac 命令。

## 2. 签名

已有同包名发行密钥时继续使用它，**不要重新生成**。若是独立分支首次发行，可将下列路径改为仓库外的私人目录，运行一次密钥生成命令。输入强口令，确保两次输入一致。

```sh
umask 077
export KEYSTORE=/private/path/assistkeep.p12
export PASSFILE=/private/path/signing.pass
keytool -genkeypair -alias assistkeep -keyalg RSA -keysize 3072 -validity 10000 \
  -keystore "$KEYSTORE" -storetype PKCS12 -dname 'CN=AssistKeep Release'
```

将相同口令安全保存到仅本人可读的 `PASSFILE` 第一行。密钥别名默认为 `assistkeep`，可通过 `KEY_ALIAS` 覆盖。不在命令行明文输入密码，不将签名目录放进仓库。

```sh
./tools/build.sh
"$ANDROID_SDK_ROOT/build-tools/36.0.0/apksigner" verify --verbose --print-certs build/AssistKeep.apk
```

初始维护者签名证书 SHA-256 为 `21abbdf009ca6f19a03e2f3ce6ef2f61a35b8f8380cfbe97d7cf9e9ffed8ecb7`。可公开证书指纹，不能公开密钥。使用独立密钥构建时，指纹会不同，无法覆盖安装原签名版本。

## 3. 本地归档

更新清单版本号、界面版本、变更记录与发布说明。检查每个文件及 Git 状态。归档工具使用明确清单，不包含工作区、隐藏凭据或 Git 历史。若添加源码文件，也应同步更新归档清单。

```sh
python3 tools/archive.py --apk build/AssistKeep.apk --out build/release
```

将源码包解压到空目录后重新运行测试和构建。验证签名、APK 包名、权限、桌面入口以及系统选择不变。荣耀单独检查 YOYO 状态。新增品牌需区分离线模拟和实机按键结果。不要将 `build/`、设备备份或本地报告上传到 Git 仓库。

## 4. 发布前人工复核

1. 检查 MIT 授权和署名、仓库名称、提交邮箱及可见性，确认只包含项目文件。
2. 在仓库 Security 页面开启私密漏洞报告。仓库主页摘要可使用「检查长按电源键是否跟随 Android 默认助理。支持荣耀 Magic8 Pro，提供小米、OPPO、vivo 实验性诊断和可回滚试用」。
3. 提交源代码，经本人确认后将目标提交推送到选定的 GitHub 仓库。建议先使用私有仓库复核。
4. 在同一提交上创建版本标签和 Release 草稿。参考[发布说明](ReleaseNotes.md)，附带已验证的 APK、源码包和 SHA256SUMS。确认后再发布。
5. 确认首页配图正常，下载链接可用，重新下载的文件和本地校验值相同。

工具没有内置推送、上传、自动发布或读取 GitHub 令牌的步骤。
