# 编译与签名

直接安装请下载 [AssistKeep.apk](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.apk)。要自己编译，可以下载 [AssistKeep.zip](https://github.com/zaoyichi-wq/AssistKeep/releases/latest/download/AssistKeep.zip)，解压后在项目目录打开终端。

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

首次构建需要 curl。脚本从 Maven Central 下载[依赖清单](../tools/deps.lock)中的 Shizuku API 组件，每次都核对 SHA-256。默认缓存为 `build/deps`，可用 `DEPS_DIR` 指定目录。已有缓存时可用 `OFFLINE=1 ./tools/build.sh` 离线构建。[第三方许可](../NOTICE.txt)随 APK 和源码分发。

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

更新清单版本、界面版本、电脑工具的 APK 版本检查、变更记录与发布说明。检查每个文件及 Git 状态。归档工具使用明确清单，不包含工作区、隐藏凭据或 Git 历史。若添加源码文件，也应同步更新归档清单。

电脑装有 `mksh` 或 `ksh` 时，测试还会在临时目录模拟 ColorOS 的按键分派、重复启动、切换和停止。没有这些命令时这一项会跳过。正式发布前建议用 Android 同代的 `mksh` 运行。

```sh
python3 tools/archive.py --apk build/AssistKeep.apk --out build/release
```

`build/release/` 中会生成三个附件。`AssistKeep.apk` 是手机安装包，`AssistKeep.zip` 是带电脑工具的源码包，`SHA256SUMS` 记录两份文件的 SHA-256。

## 4. 发布

解压源码包并重新构建，确认文件完整。用同一提交打标签，创建 Release 并上传三个附件，保留文件名以便首页的下载链接始终指向最新版。

发布前检查签名和文件清单。私钥、口令、手机备份和本地报告都留在自己的电脑上。
