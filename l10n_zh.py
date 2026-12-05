#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Moonlight iOS 简体中文界面补丁：只改界面上真正显示的字符串，不动代码标识符。"""
import os
import re
import sys

# 出现在故事板 text=/title= 属性中的文案（含短词）
STORY_MAP = {
    "Resolution": "分辨率",
    "Frame Rate": "帧率",
    "Bitrate: 10 Mbps": "码率：10 Mbps",
    "Touch Mode": "触屏模式",
    "On-Screen Controls": "屏幕虚拟按键",
    "Optimize Game Settings": "优化游戏设置",
    "Multi-Controller Mode": "多手柄模式",
    "Swap A/B and X/Y Buttons": "交换 A/B 与 X/Y 按键",
    "Play Audio on PC": "声音在电脑上播放",
    "Preferred Codec": "首选编码格式",
    "HDR (Beta)": "HDR（测试版）",
    "Frame Pacing Preference": "画面流畅度偏好",
    "Citrix X1 Mouse Support": "Citrix X1 鼠标支持",
    "Statistics Overlay": "显示性能统计",
    "Touchscreen": "触屏直点",
    "Touchpad": "触控板",
    "Off": "关闭",
    "Full": "完整",
    "Simple": "简洁",
    "Auto": "自动",
    "Single": "单手柄",
    "Custom": "自定义",
    "Yes": "是",
    "No": "否",
    "Lowest Latency": "最低延迟",
    "Smoothest Video": "画面最流畅",
    "Safe Area": "安全区域",
    "Settings": "设置",
    "1080p": "1080p",
    "720p": "720p",
    "360p": "360p",
    "4K": "4K",
    "60 FPS": "60 帧",
    "30 FPS": "30 帧",
    "120 FPS": "120 帧",
    "H.264": "H.264",
    "HEVC": "HEVC",
    "AV1": "AV1",
}

# 只替换 @"..." 字符串字面量中的文案
CODE_MAP = {
    "Bitrate: %.1f Mbps": "码率：%.1f Mbps",
    "Cancel": "取消",
    "OK": "确定",
    "Add Host Manually": "手动添加电脑",
    "Searching for PCs on your network...": "正在搜索局域网内的电脑…",
    "Select Host": "选择电脑",
    "Select New Host": "添加电脑",
    "Online - Paired": "在线 · 已配对",
    "Online - Not Paired": "在线 · 未配对",
    "Offline": "离线",
    "Pairing": "正在配对",
    "Pairing Failed": "配对失败",
    "Already Paired": "已配对",
    "Trying to pair": "正在尝试配对",
    "Remove Host": "删除这台电脑",
    "Wake PC": "唤醒电脑",
    "Wake-On-LAN": "网络唤醒",
    "View All Apps": "显示全部应用",
    "Hide App": "隐藏应用",
    "Show App": "显示应用",
    "Launch App": "启动应用",
    "Resume App": "继续运行",
    "Quit App": "关闭应用",
    "Quit Running App and Start": "关闭正在运行的应用并启动",
    "Connecting": "正在连接",
    "Connection Failed": "连接失败",
    "Connection Interrupted": "连接中断",
    "Connection Terminated": "连接已终止",
    "Connection Help": "连接帮助",
    "Network Error": "网络错误",
    "Updating hosts...": "正在刷新电脑列表…",
    "Enter the following PIN on the host machine: %@\\n\\nIf your host PC is running Sunshine, navigate to the Sunshine web UI to enter the PIN.":
        "请在电脑上输入下面的配对码：%@\\n\\n如果电脑上运行的是 Sunshine，请打开 Sunshine 网页控制台填写这个配对码。",
    "If Moonlight doesn't find your local gaming PC automatically,\\nenter the IP address of your PC":
        "如果没自动搜到你的电脑，\\n请手动填写电脑的 IP 地址",
    "Successfully sent wake-up request. It may take a few moments for the PC to wake. If it never wakes up, ensure it's properly configured for Wake-on-LAN.":
        "唤醒指令已发送，电脑可能需要一点时间才会开机。如果一直没反应，请检查网络唤醒设置。",
    "Host MAC unknown, unable to send WOL Packet": "不知道电脑的 MAC 地址，无法发送唤醒指令",
    "Enter Custom Resolution": "输入自定义分辨率",
    "Custom Resolution Selected": "已选择自定义分辨率",
    "Video Width": "画面宽度",
    "Video Height": "画面高度",
    "Unsupported on this device": "这台设备不支持",
    "Set PC/Game resolution: ": "同步电脑/游戏分辨率： ",
    "Custom resolutions are not officially supported by GeForce Experience, so it will not set your host display resolution. You will need to set it manually while in game.\\n\\nResolutions that are not supported by your client or host PC may cause streaming errors.":
        "自定义分辨率不受 GeForce Experience 官方支持，所以不会自动改电脑分辨率，需要在游戏里手动改。\\n\\n手机或电脑不支持的分辨率可能导致串流出错。",
    "An error occured trying to parse xml.": "解析数据出错。",
    "Another pairing attempt is already in progress.": "已有另一个配对正在进行，请稍后再试。",
    "Device not paired to PC": "这台手机还没有和电脑配对",
    "Failed to connect to PC": "无法连接到电脑",
    "Failed to resolve host.": "找不到这台电脑。",
    "Failed to launch app": "启动应用失败",
    "Quitting App Failed": "关闭应用失败",
    "%@ is currently running": "%@ 正在运行",
    "NVIDIA GameStream End-of-Service": "NVIDIA GameStream 已停止服务",
    "Network Test Complete": "网络测试完成",
    "Test Network": "测试网络",
    "Help": "帮助",
}

ROOT = sys.argv[1] if len(sys.argv) > 1 else "src"
story_hits = code_hits = 0
files_touched = 0

for dirpath, _, filenames in os.walk(ROOT):
    for fn in filenames:
        path = os.path.join(dirpath, fn)
        if fn.endswith(".storyboard"):
            with open(path, encoding="utf-8", errors="surrogateescape") as f:
                text = f.read()
            orig = text
            for en, zh in STORY_MAP.items():
                for attr in ("text", "title", "placeholder"):
                    pat = attr + '="' + en + '"'
                    rep = attr + '="' + zh + '"'
                    n = text.count(pat)
                    if n:
                        story_hits += n
                        text = text.replace(pat, rep)
            if text != orig:
                files_touched += 1
                with open(path, "w", encoding="utf-8", errors="surrogateescape") as f:
                    f.write(text)
        elif fn.endswith(".m"):
            with open(path, encoding="utf-8", errors="surrogateescape") as f:
                text = f.read()
            orig = text
            for en, zh in CODE_MAP.items():
                pat = '@"' + en + '"'
                rep = '@"' + zh + '"'
                n = text.count(pat)
                if n:
                    code_hits += n
                    text = text.replace(pat, rep)
            if text != orig:
                files_touched += 1
                with open(path, "w", encoding="utf-8", errors="surrogateescape") as f:
                    f.write(text)

print(f"storyboard replacements: {story_hits}, code replacements: {code_hits}, files: {files_touched}")
