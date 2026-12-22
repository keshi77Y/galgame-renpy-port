# 贡献指南

欢迎提交能复现的 Ren’Py 移植问题、文档修订或合成测试。请先搜索相似记录，再把问题缩小到一次交互。

1. 写明引擎版本、平台、起始状态和最短操作。说明预期依据来自原作观察、移植约定还是待验证的假设。
2. 记录动作前后的事件、界面、历史长度或触控区域。使用虚构的编号和文本，参考[合成反例](examples/mistap.json)与[记录格式](skills/galgame-renpy-port/references/validation.md)。
3. 修改脚本时附上失败和成功用例。在根目录执行 `python -m unittest discover -s tests -v`，写清真实设备或引擎上另行验证过的项目。
4. 性能问题附上指标单位、采样时点和复测次数。一次操作后内存升高还需检查后续变化。

请只提交有权按 [MIT](LICENSE) 分享的原创内容。请勿上传游戏包、原作脚本、图片、存档、完整日志、个人路径或设备标识。插画另行管理。

## Reporting in English

Include the engine version, platform, starting state, shortest input sequence and the first observed difference. Share synthetic data only. Run the tests above and distinguish checks on fixtures from observations on hardware.
