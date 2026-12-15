# DCSS 3D v1.1 · 2026-12-16

基于 Dungeon Crawl Stone Soup 0.35.0。支持 Windows 10/11 x64 和 Linux x86-64。完整包已包含 Python、游戏引擎和音频资源。

## 探索与战斗

- 按 `o` 自动探索时，生命值和魔法值随移动刷新，途中回满也能及时看到。
- 修复升级时属性选择按钮偶尔消失的问题。现在可以点击属性或用键盘选择。
- 射击、投掷、指定近战目标、使用魔杖和选择闪现落点时保留第一人称画面，并显示局部瞄准地图。
- 施法时如果提示范围内没有有效目标，再按 `Z` 选择法术即可手动瞄准。自动战斗找不到目标时的提示也更明确。
- 修复蝙蝠形态下的第一人称视角。场景音乐切换时先淡出上一首，避免多首乐曲同时播放。

## 菜单与中文显示

- 修复商店、购物清单、装备管理和物品详情中的界面回退。查看书中法术后，可按 Esc 逐层返回。
- 修正双栏列表、数字选项和重复字母的鼠标点击位置，改善窄窗口下的翻页操作。按 F2 切回第一人称时恢复原菜单。
- 补译怪物资料、战斗反馈、装备效果、技能训练、法术和地形说明，以及开场、探索中断和死亡战报等提示。
- 消息历史可翻阅本次游戏最近 500 条消息。过滤历史与新导出角色记录中的内部地图数据。角色导出文件仍保留原版英文格式。

## 下载与升级

下载 **DCSS_3D_v1.1.zip**，完整解压到新目录。Windows 双击 `DCSS_3D.cmd`，Linux 在解压目录执行 `bash DCSS_3D.sh`。GitHub 自动生成的 Source code 压缩包不含完整运行环境。

从 v1.0 升级时，请先退出游戏并备份旧目录。若要继续第一人称进度，可在首次启动前将旧版的 `game` 文件夹复制到新版目录。两个版本的进度不会自动同步。

## English

DCSS 3D v1.1 improves live health and magic updates during auto-explore, level-up controls, first-person targeting, nested menus, mouse selection and music transitions. It expands Chinese translations and keeps internal map data out of message history and new character dumps.

Download **DCSS_3D_v1.1.zip** for Windows or Linux x86-64. Extract to a new folder and run `DCSS_3D.cmd` on Windows or `bash DCSS_3D.sh` on Linux. No separate Python installation is required. Back up v1.0 before copying its `game` folder to resume first-person saves.

Windows 版已使用真实引擎和隔离存档复测，28 项自动化测试通过。Linux 运行包已校验，未做实机游玩测试。
