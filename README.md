# Ren’Py 视觉小说移植 Skill

[English](README.en.md)　·　[使用 Skill](skills/galgame-renpy-port/SKILL.md)　·　[Godot 版](https://github.com/keshi77Y/galgame-godot-port)　·　[八章图册](https://github.com/keshi77Y/galgame-godot-port/tree/artbook)　·　[下载 PDF](https://raw.githubusercontent.com/keshi77Y/galgame-godot-port/artbook/VN-Porting-Illustrated.pdf)

**快读按钮已经变灰，为什么点一下仍会跳过一句对白？**

从空快档开始，检查 Screen 的遮挡范围、Action 的可用状态，以及底层对白推进是否收到了同一次触摸。用 Ren’Py 的对白、选择、Screen 和 ATL 表达原作行为。遇到外置解释器时，逐项核查已读、预测、读档与回滚。

[![从第一句到第一次选择，点击翻阅八章图册](https://raw.githubusercontent.com/keshi77Y/galgame-godot-port/artbook/pages/01.png)](https://github.com/keshi77Y/galgame-godot-port/tree/artbook)

## 复现一次误翻页

在仓库根目录运行，需 Python 3.11 或更高版本。以下命令只读合成记录，无需原作、手机或引擎 SDK。

```sh
python skills/galgame-renpy-port/scripts/check_port.py
python skills/galgame-renpy-port/scripts/check_port.py --observed examples/mistap.json
```

第一条检查 16 步操作与 3 个控件，应返回 `"ok": true`。第二条**预期失败**，返回码为 `1`。打开[反例](examples/mistap.json)，与[正常记录](skills/galgame-renpy-port/assets/observed.json)对照。第 7 步本应只处理空快档，反例却把事件编号和历史条数都从 0 改成了 1。检查器会报出 `step 7`。其余行刻意保持一致，便于定位单个差异。

接入自己的项目时，先写下原作或批准的移动端行为，再独立采集实际记录。修复后检查相邻区域能否正常翻页，避免扩大拦截范围。详见[验收方法](skills/galgame-renpy-port/references/validation.md)。

## 运行测试与引擎样例

```sh
python -m unittest discover -s tests
```

要让 Ren’Py 运行独立逻辑样例，换成自己的工具路径执行下列命令。

```sh
python skills/galgame-renpy-port/scripts/run_probe.py --renpy-sdk "PATH/TO/renpy-sdk"
```

样例在临时项目的 SDK lint 初始化阶段执行。没有启动实际阅读画面。另提供可选的 PNG 局部差异测量，需要 Pillow。接入真实记录请读[自动化验收](skills/galgame-renpy-port/references/validation.md)。

## 在 Codex 中使用

将本项目中完整的 [`skills/galgame-renpy-port/`](skills/galgame-renpy-port/) 目录放到本地 Codex 技能目录，保留同级的 `SKILL.md`、`agents/`、`scripts/`、`assets/` 和 `references/`。按 [Codex 安装说明](https://developers.openai.com/codex/skills/)，个人使用时放在 `~/.agents/skills/galgame-renpy-port/`，仅当前项目使用时放在 `.agents/skills/galgame-renpy-port/`。已有同名版本时，先对照改动。也可直接阅读目录并独立执行脚本。

> 请用 `$galgame-renpy-port` 检查当前工程。定位空档点击、读档续句和返回正文的输入路径。保留我的桌面布局，另给出适合单手操作的 Android 方案。按原作行为、批准的变化、实际测得的结果和未测事项交付。

## 工程索引

| 板块 | 工程材料 |
| --- | --- |
| 01 范围与基线 | [玩法识别、证据与最小可玩片段](skills/galgame-renpy-port/references/workflow.md) |
| 02 双端移植差异 | [九项差异、互相借鉴与配对实验](skills/galgame-renpy-port/references/differences.md) |
| 03 专用适配 | [Ren’Py 运行端实施指南](skills/galgame-renpy-port/references/engine.md) |
| 04 视觉与功能 | [UI 状态表、时间采样与差异定位](skills/galgame-renpy-port/references/ui.md) |
| 05 性能 | [资源预算、内存和可交互时延](skills/galgame-renpy-port/references/performance.md) |
| 06 Android | [PC 输入映射、三种布局与返回规则](skills/galgame-renpy-port/references/android.md) |
| 07 自动化 | [检查脚本说明](skills/galgame-renpy-port/references/validation.md) · [验收用例表](skills/galgame-renpy-port/assets/checklist.csv) |
| 08 扩展 | [《近月 2 FV》观察及下一部作品接入](skills/galgame-renpy-port/references/qlie.md) |

## 案例与许可

[《近月 2 FV》双引擎研究](https://github.com/keshi77Y/renpy-godot-porting-study)记录了一部 QLiE 作品的两套独立实现。本仓库提供移植方法、合成样例和验收脚本。当前没有通用的一键转换器。新作品需要另行验证原生指令、资源关系与操作规则。

[下载主分支 ZIP](https://github.com/keshi77Y/galgame-renpy-port/archive/refs/heads/main.zip) 可单独取得轻量版工程。原创文档、脚本和合成样例采用 [MIT 许可](LICENSE)。[八章图册](https://github.com/keshi77Y/galgame-godot-port/tree/artbook)、插画与角色设计独立管理，未包含在 MIT 授权中。仓库不提供原作素材、私有移植管线、设备原始记录或游戏安装包。

[贡献指南](CONTRIBUTING.md)　·　[跨版本回归检查工具 Zetesis Logon](https://github.com/keshi77Y/zetesis-logon)
