# Anarlog 简体中文版 · Windows x64

[下载最新版](https://github.com/yzsgjw/Anarlog-CN/releases/latest) · [原版英文说明](README.en.md) · [上游仓库](https://github.com/fastrepl/anarlog) · [自动构建](https://github.com/yzsgjw/Anarlog-CN/actions/workflows/chinese.yml)

> **二次开发声明**：本项目是 yzsgjw 维护的非官方中文分支，基于 Fastrepl, Inc. 的 Anarlog 社区客户端。仅补充简体中文界面资源并制作 Windows 免安装包，不代表官方，不提供商业授权或付费服务。

Anarlog 是一款本地优先的 AI 会议笔记工具。它可以从设备音频转录会议，不需要机器人加入通话。笔记与转录文本保存在本地 SQLite 中，可导出 Markdown。请在录音前征得与会者同意；选择云端转录、同步或外部 AI 服务时，相关内容可能发送到服务商。

## 下载与使用

1. 在发布页下载 `Anarlog-CN-版本号-win-x64.zip` 和对应的 `.sha256`，而不是 GitHub 自动生成的源码包。可用 PowerShell 的 `Get-FileHash 文件名.zip` 核对摘要。
2. 备份重要笔记并完全退出原版。解压到新目录，运行 `anarlog.exe`。免安装不代表数据隔离，可能与原版共用数据。
3. 在 **Settings → General → Language & Region → Language** 中选择简体中文。主要语言也可能影响摘要和聊天；会议语音识别语言可另行设置。

**版本限制**：2.0.20 中文包覆盖 1,953 条内嵌资源，其中补译 104 条。未纳入语言表的文字仍可能是英文。受资源空间限制，此版俄语界面回退为英文。修改后的主程序没有官方数字签名；需要官方签名请使用[原版下载](https://anarlog.so/download/)。应用内更新可能恢复官方版本。

## 提交翻译与构建

在 [cn/zh.json](cn/zh.json) 补充原文及译文，保留 `{0}`、`{names}` 等占位符。欢迎通过合并请求提交改进。原版已有译文优先使用。

本项目跟踪官方稳定发布包，不自动合并上游开发分支，也不从头编译 Rust。每天检查一次新版本，可在 Actions 手动触发。工作流核验官方安装包摘要及签名，解包后补齐缺失翻译，检查资源格式与占位符，测试 ZIP 后发布。若上游已包含完整词表，保留原主程序。缺词或格式不兼容时停止，等待维护者处理。上游工作流保存在 `.github/upstream-workflows/`，不在本分支执行。

本地复现：在 Windows 安装 Python 3.8+ 和 7-Zip，将官方 x64 安装包保存为 `setup.exe`，核对上游 SHA-256 与 Fastrepl 签名后，在仓库根目录执行：

```powershell
7z x setup.exe -oextracted
python cn/build.py extracted Anarlog-CN
7z a -tzip Anarlog-CN.zip Anarlog-CN
7z t Anarlog-CN.zip
```

## 许可与致谢

社区客户端版权归 Fastrepl, Inc. 及相应权利人所有，保留 [MIT 许可证](LICENSE)。`enterprise/` 下的企业组件受[独立商业许可](LICENSE.enterprise)约束，不属于本项目汉化和打包范围。第三方组件沿用各自许可。

感谢 [Fastrepl 与上游贡献者](https://github.com/fastrepl/anarlog/graphs/contributors)、[MeguruNo1 的中文翻译](https://github.com/fastrepl/anarlog/pull/8996)及[上游审校与合入工作](https://github.com/fastrepl/anarlog/pull/9000)。
