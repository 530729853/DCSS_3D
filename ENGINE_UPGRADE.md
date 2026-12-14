# DCSS 3D 原版引擎升级交接文档

供接手升级的 AI 使用。本文记录前端 v1.0 和 DCSS 0.35.0 的实际实现。以后接手时先核实当前版本，再决定哪些步骤仍适用。用户只要求评估时，交付差异与方案即可。用户要求适配时，在独立目录完成修改和验证。公开发布需有明确授权。

## 1. 从这里开始

1. 记录当前前端版本、Git 提交、Windows 和 Linux 引擎版本、目标 DCSS 标签及目标平台。用户说“最新正式版”时，查 [DCSS 官方 Releases](https://github.com/crawl/crawl/releases)，排除预发布和开发快照。前端与原版各自编号。
2. 先读本地修改和用户要求。保留当前可玩的目录、存档和发行包，用干净副本建立候选版。不能用新版引擎打开用户唯一的存档，读档本身就可能改写文件。
3. [v1.0 项目仓库](https://github.com/530729853/DCSS_3D/tree/v1.0)包含前端源码。运行基线用 [Releases](https://github.com/530729853/DCSS_3D/releases/tag/v1.0) 中的 `DCSS_3D_v1.0.zip`。GitHub 自动生成的源码包缺少引擎、运行时、部分依赖和 `app/music/game.pcm`。若本地已有更新的开发代码，先比较与对应发行版的差异，保留未发布的修复。
4. 下载目标版本的官方源码、Windows console 版和 Linux x86-64 console 版，记录下载地址、版本输出和 SHA-256。核对官方提供的校验值。先单独运行原版，再接入前端。某个平台缺少对应引擎时，单列为未适配。

v1.0 基线提交为 `04b54870e570fdfd8865e0bf00af356107da1aed`。完整 ZIP 的 SHA-256 为 `1d22716404036ca1364a75a827b668ef9b452b552ed7d59bf26b87f0b9e7ac6e`。这两个值仅用于核对该基线。

在项目根目录用 PowerShell 做只读盘点。解压版没有 Git 历史时跳过前两条。

```powershell
git status --short --branch
git describe --tags --always
Get-FileHash .\linux\runtime.tar.gz -Algorithm SHA256
Get-ChildItem app -Recurse -File -Include *.py,*.json | Select-String -Pattern '0\.35|ZVIEW|ZOBJ|stone_soup-console' -List | Select-Object -ExpandProperty Path
.\runtime\python.exe -B -X utf8 -c "import json,pathlib; d=json.loads(pathlib.Path('app/models.json').read_text(encoding='utf8')); print('species',len(d['species']),'max ID',max(map(int,d['species'])),'terrain',len(d['features']),'capacity',512-17*17)"
```

## 2. 先判断原版改动影响哪一层

DCSS 决定规则和每回合结果。前端通过伪终端控制原版进程，使用 Lua 采集场景，再结合终端文字驱动界面与音效。升级时先对照原版两个标签的变更日志和源码。即使只升级补丁版本，也要验证实际接口。

| 原版变化 | 优先检查 | 要确认的结果 |
|---|---|---|
| 数值、AI、掉落或战斗规则 | 原版更新日志、同一局的 F2 原版画面 | 继承引擎结算，前端显示一致 |
| 怪物、物品、地形、云雾定义 | `app/models.json`、`app/entities.py`、`app/atlas.py` | ID、名称、模型、阵营对应正确 |
| 地图尺寸、分支、建筑模板 | `app/renderer/native.py`、`world.py`、`catalog.py` | 坐标、门、楼梯、可通行格和建筑区域一致 |
| Lua、巫师命令或可见范围 | `app/session.py`、`app/entities.py`、`app/combat_fx.py` | 场景能完整同步，查询不多耗回合 |
| 菜单、消息、快捷键 | `app/lobby.py`、`play.py`、`event_controls.py`、`dashboard.py` | 正确识别页面，按键与确认操作正确 |
| 新法术、装备和反馈 | `app/spell_fx.py`、`held.py`、`hand_art.py`、`sound_events.py` | 表现与实际事件匹配，无漏报或重复触发 |

## 3. 按依赖顺序接入

### A. 引擎、数据与启动器

- Windows 先在候选目录放入新版完整引擎和同版 `dat`，保留项目自己的 `zh_console` 及其依赖，逐项合并汉化数据。检查 `Classic.cmd`、`app/encounter.py` 的 `GAME`、`app/renderer/world.py` 的 `dat/des` 路径、`runtime/python314._pth` 和 `.gitignore`。引擎目录改名后确认 Git 没有漏掉汉化源码。原版 `dat/des/test` 必须按官方包保留，0.35.0 缺少 `suite-los.des` 会启动失败。
- Linux 的 `app/linux_pty.py` 实际执行 `linux/runtime/squashfs-root/usr/bin/crawl`，并在工作目录把 `dat` 链接到上面的共享引擎目录。检查链接目标、动态加载器和库。重打 `linux/runtime.tar.gz` 时保留执行权限与符号链接，更新 `linux/sources.txt`、`DCSS_3D.sh` 的 SHA-256 和解压标识（基线为 `.ready-10`）。避免旧解压目录混入新版。分别验证首次解压和再次启动。
- 检查 `app/lobby.py`、`app/play.py`、`app/session.py`、`app/renderer/native.py`、英文界面表、两份说明和许可证中的版本信息。逐处区分前端版本、引擎版本和历史来源，避免全局替换。

### B. 先打通一局的状态同步

1. 用临时新角色启动。检查 `app/session.py` 的 `Game.__init__`、`CONFIG`、`ready()`、`marker()`。v1.0 内部终端为 90×32。识别依赖第 3 行的 `Health:` 和第 11 行前 33 列的 `@`。卡在加载画面时先记录完整终端行及行号，区分引擎报错、未识别页面和 Lua 失败。
2. `ready()` 调用 `collect_scene()`，以 `ZOBJ` 传分段数据，以 `ZVIEW` 传同步标记。检查 `ERR`、分页、缺页和重复帧。对照 `Game.synchronize()`、`entities.decode()`，验证密集场景及没有怪物的空场景。
3. `Game.snapshot()` 通过巫师解释器调用 `Reader.read()` 读取整层。核对确认提示、`you.pos()`、`dgn.grid()`、`dgn.vault_at()`、`combat_fx.VITALS`。v1.0 按 80×70 读取，每批 7 行。地图变化时同步修改采集、解码和边界检查。开门或挖墙后，比较增量刷新和 F4 整层重读结果。
4. 在同一局用 F2 核对坐标、人物、怪物、物品及回合变化。跨版本同一种子也可能生成不同地图，不应据此判定渲染错误。

### C. 更新定义表，检查编码容量

从目标版本源码及运行时输出核对怪物枚举、物品、神器、地形和云雾。先查有没有可复用的生成脚本。v1.0 仓库没有随附一键更新工具。若需新写提取器，将它和测试留在开发区，记录源码标签、构建条件和生成命令。

- 导出新增、删除、改名、编号变化的清单。用枚举名或核实过的稳定标识继承美术和翻译，再按新引擎实际 ID 生成映射。不要按列表顺序直接套用旧 ID。抽查 `m:type()` 与 F2 原版名称，尤其是新增条目前后的旧怪物、友军和召唤物。
- v1.0 有 692 个物种记录，最大 ID 为 815。检查最大编号与保留区间，单看记录数量不够。怪物编码使用 1000 的偏移，另有伤势、物品、云雾和陷阱等区间。未识别对象要有可辨认的回退显示和诊断记录，不能冒充其他已知对象。
- **地形基线为 220/223。** 每条记录 24 位，其中 9 位位置码共 512 个值，17×17 视野占 289 个，其余 223 个用于地形连续段。若超限，重新设计编码并同步修改 Lua 写入、Python 解码、`Game.update_terrain()` 和分页逻辑。只去掉断言会造成错误。测试首末编号、连续 1 格和 16 格、跨页及视野边界。金币和技能统计也用到 289，须区分用途。
- 更新 `names_zh.json`、`features_zh.json`、`descriptions_zh.json`、`ui_en.json` 及相关翻译表。按 F3 对照两种语言。检查 `sound_events.py` 中匹配英文战报的规则，尤其是新版改词后可能静默失效的事件。

## 4. 存档与回退

保留旧程序及其完整的 `game/` 和经典模式存档。新旧引擎使用互相独立的工作目录。查官方跨版本读档说明，然后只用副本实测。先验证新建和新版自身续玩，再验证旧档导入。记录迁移前后原文件哈希、角色、楼层、背包和读档结果。迁移失败时明确说明支持范围，保留旧版续玩入口。

特别检查 `app/Encounter.cs`，它是庄园启动所需的 0.35 种子存档。若目标版本不兼容，单独处理庄园迁移或重建并验证地图和角色。不要把个人存档作为替代品。相机 JSON 与存档摘要关联，旧缓存、锁文件和 Linux 的旧符号链接不应随候选包分发。

回退时关闭候选版，重新运行保留的旧程序和旧档。不要让旧引擎读取新版已经保存过的副本。

## 5. 最低验证清单

分别记录 Windows x64 和 Linux x86-64 的通过、失败、未测及证据。压缩包校验不能替代实机运行。测试用独立临时目录，截图、日志和测试脚本留在发行包外。

- [ ] 从全新解压目录启动，验证大厅、新建、教程、保存退出、重启续玩、庄园、导入副本。Windows 另测 `Classic.cmd` 和带空格路径的拖放，Linux 另测二次启动。
- [ ] 移动、开门、上下楼、地图寻路、自动探索中断、地形变化、F2 切换、F3 双语、F4 重读。核对画面与引擎回合一致。
- [ ] 新旧怪物各抽样，检查友敌、血量、状态、物品堆、云雾、施法和战斗反馈。用原版详情核对实际身份，不能只看模型是否出现。
- [ ] 背包、装备、技能、信仰、事件分页和取消操作。用临时角色验证死亡确认和存档删除恢复。第一人称 Q 保存，原版大写 S 保存，原版大写 Q 会放弃角色。
- [ ] 本地音乐与动作音效、音量设置、SSH 静音、窄窗口、中文路径和英文路径。核对新旧存档互不影响。

若本机仍有同级 `DCSS_3D_v0.3/测试/`，可参考其中的大厅入场、上下楼、自动行进、中英切换等回归脚本。先审查写入位置，把脚本副本的根目录指向候选版，旧路径 `app/风格展厅` 对应 `app/renderer`。确认实际导入模块路径，避免误测旧版。

## 6. 交付给用户

先说明能否升级、哪些平台已验证、旧档能否继续。附上版本号、实际改动、未解决问题、证据路径和回退方式。若没有实测，明确标注，不给未经测量的复用率。

用户要求发布时，再从干净目录制作完整 ZIP。保留音频、运行时、原版数据、署名、许可证和对应引擎源码，排除私人存档、设置、缓存和测试材料。核对 Git 跟踪清单、ZIP 清单及 SHA-256。在新目录解压复测后使用新标签发布，保留旧发行版。源码仓库与可运行下载包要分别说明。
