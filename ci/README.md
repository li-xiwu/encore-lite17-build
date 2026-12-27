# 只给 iOS 17.1.x RootHide 用的编译

除 `ci/` 和 `.github/` 外，全部文件都来自 https://github.com/px86-dev/Encore-Lite/pull/82 的提交 `0d7d2cc`，未改动，许可证见 `LICENSE`（GPL-3.0）。

- `ci/ref-17.1/`：iOS 17.1.2 系统库的接口名清单（压缩），在 Windows 上用 PR 自带的解析代码生成，不含系统库本身。
- `ci/prepare.py`：把清单放到编译脚本要读的位置，并从 Xcode 的 SDK 生成另一份清单。
- `.github/workflows/build.yml`：手动启动，用 Xcode 27.1 编译，结果在该次运行的 Artifacts 里保留 7 天。

与作者的做法不同：没有 iOS 18.6 的接口清单，只在 18.6 系统库里、SDK 和 PR 的常用清单都没有的接口不会导出。
已知受影响的写在 `ci/extra-wanted.txt`，目前是网页登录用的 `ASWebAuthenticationSessionCallback`。

状态：没验证。提交 8edc2c5 在云端编译成功，并在电脑上对照 17.1.2 的系统库核对过，没有在手机上装过。
