# Moonlight iOS 自编译版（未签名 IPA）

基于 [moonlight-stream/moonlight-ios](https://github.com/moonlight-stream/moonlight-ios) 的补丁构建设计，用 GitHub Actions 的 `macos-15` 直接打出**未签名 IPA**。
所有改动都以补丁脚本的形式写在 `.github/workflows/build.yml` 里，不预置二进制、不托管别人的安装包。

## 已包含的改动

| 版本 | 内容 |
| --- | --- |
| v1–v3 | 解除 iOS「只支持局域网添加电脑」限制；界面中文化（storyboard + 代码字符串）；免配对码 |
| v4 | 启动时自动清理历史主机并重新发现；固定主机地址自动添加 |
| v5–v6 | 强制默认参数（1080p / 60fps / 码率 / 触控模式 / 帧同步） |
| v7 | 码率 15000 → 10000 kbps |
| v8 | 按键不再退出串流（屏蔽 `PLAY/BACK/LB/RB` 组合、`streamExitRequested` 置空、切后台不断流） |
| v9 | **虚拟键盘 + 触控板覆盖层**：左下 F1–F12 / Esc / Tab / 方向键 / WASD / 空格 / 回车 / 退格 / Shift，右侧整块触控板（单指移动、轻点左键、双指轻点右键、长按拖拽、双指滑动滚轮），左上角「键鼠」按钮可收起 |

## 自己构建

1. Fork 本仓库。
2. 在 **Settings → Secrets and variables → Actions → Variables** 新建变量 `LM_HOST_IP`，值填你电脑的公网或局域网 IP（不填则使用占位地址 `192.168.1.100`）。
3. 打开 **Actions → build-ipa → Run workflow**。
4. 约 6–8 分钟完成后，在该次运行的 Artifacts 里下载 `Moonlight-zh-nopin-ipa`，解压得到 `.ipa`。

> 注意：本仓库不会自动改你的公网 IP。公网 IP 变动后，改一次变量 `LM_HOST_IP` 再重新跑一次即可。

## 安装

未签名 IPA 需要自签或用侧载工具：

- **AltStore / SidekiStore**：免费 Apple ID 签名，有效期 7 天，到期重装
- **Sideloadly**：Windows 上直接签名安装
- 有开发者账号可自行重签，签名有效期 1 年

## 已知限制

- **不支持把手机/平板麦克风回传到电脑**。Moonlight 与 Sunshine 的协议里没有反向音频通道，`Limelight.h` 也没有对应接口，这不是补丁能补出来的。要录人声请用系统「屏幕录制」并打开麦克风，或在电脑端另开语音。
- iOS 版同一时刻只支持一种指针输入（触控板 / 直触），不能像安卓那样分屏键鼠。
- 默认按主机原生分辨率与刷新率串流。老旧设备建议在 App 里手动改成 1080p / 60fps / H.264，否则解码扛不住会黑屏闪退。
- Sunshine 端采集方式建议 `wgc`；超宽屏上 `ddx` 容易采集到黑图。

## 协议与合规

- 上游 Moonlight 为 **GPLv3**，本项目同样以 **GPL-3.0** 发布，完整许可见 `LICENSE`。
- 分发本仓库构建出的 IPA 时，必须同时提供对应源码（即本仓库）。修改内容全部以可读补丁形式公开在 workflow 中，可复现、可审计。

## 安全提醒

补丁默认**关闭配对弹窗与 PIN 校验**，目的是省掉每次连接的配对流程。这等价于把你的电脑串流端口对该地址开放给任何能连上它的人。请只在可信网络、个人设备上使用；不要把开启 UPnP + 免配对的 Sunshine 暴露在公网后不管。

## 免责声明

仅供个人学习与自用设备互连。使用第三方软件串流游戏可能违反部分游戏的服务条款，风险自负。本仓库不提供任何游戏本体、破解或作弊文件。
