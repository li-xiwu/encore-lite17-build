# Encore-Lite PR 82 的编译

除 `ci/` 和 `.github/` 外，全部文件都来自 https://github.com/px86-dev/Encore-Lite/pull/82 的提交 `0d7d2cc`，未改动，许可证见 `LICENSE`（GPL-3.0）。

- `ci/ref-17.1/`：iOS 17.1.2 系统库的接口名清单（压缩），在 Windows 上用 PR 自带的解析代码生成，不含系统库本身。
- `ci/prepare.py`：把清单放到编译脚本要读的位置，并从 Xcode 的 SDK 生成另一份清单。
- `.github/workflows/build.yml`：手动启动，用 Xcode 27.1 编译，结果在该次运行的 Artifacts 里保留 7 天。

与作者的做法不同：没有 iOS 18.6 的接口清单，只在 18.6 系统库里、SDK 和 PR 的常用清单都没有的接口不会导出。
已知受影响的写在 `ci/extra-wanted.txt`，目前是网页登录用的 `ASWebAuthenticationSessionCallback`。

## 全部系统

`.github/workflows/all.yml` 编译 17.0 到 17.3.1 的完整安装包，rootless 和 RootHide 各一个。它按作者的方法从苹果官方固件（iPhone 13 mini）取 17.0、17.2、17.3 和 18.6 的系统库，只留下接口名清单；17.1 仍用 `ci/ref-17.1/`。

## 测试情况

- 提交 5209c1f 的 17.1 RootHide 包：2026-12-27 在一台 iPhone 14 Pro Max（iOS 17.1.2，RootHide）上装过。Claude 1.261223.19 能打开、能发消息、能发送文件。
- 其他系统、rootless 和完整安装包：没验证。
