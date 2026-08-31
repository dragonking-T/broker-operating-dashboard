# Opensource Preflight 扫描报告

**扫描时间：** 2026-08-31
**扫描模式：** standard（预初始化仓库，Git 历史层 N/A）
**扫描路径：** company-dashboard（尊重 .gitignore：`Financial Results/`、`v2/source-docs/`、`v2-proposal/` 已排除）
**结论：** ✓ 就绪（附建议）

## 摘要

| 等级 | 数量 |
|------|------|
| CRITICAL | 0 |
| HIGH | 0 |
| MEDIUM | 0 |
| LOW | 2 |

## 第 1 层：密钥与凭证
未发现硬编码密钥/令牌/私钥/数据库连接串。看板与管线不含任何凭证（OpenAPI 走本地 OpenD `127.0.0.1:11111`，无鉴权信息）。

## 第 2 层：个人信息（PII）
未发现真实手机号/身份证/SSN/银行卡/非示例邮箱。数据均为公司层面财务与运营指标。

## 第 3 层：内部引用
未发现内网域名 / RFC1918 地址 / 内部工具链接 / `/Users/...` 本地绝对路径。所有运营指标 `source_url` 指向 `https://www.sec.gov`（公开）。`127.0.0.1:11111`（OpenD）为本地开发地址，非敏感。

## 第 4 层：许可证合规
| # | 等级 | 文件 | 问题 | 建议 |
|---|------|------|------|------|
| 1 | LOW | (根目录) | 无 LICENSE 文件 | 发布前可添加（如 MIT）；本项目主要为数据看板，非库 |

## 第 5 层：开源规范文件
README.md ✓、.gitignore ✓、v2/build/README.md ✓。
| # | 等级 | 问题 | 建议 |
|---|------|------|------|
| 2 | LOW | 缺 CONTRIBUTING/SECURITY/CHANGELOG | 个人分析项目可选，暂不阻断 |

## 第 6 层：Git 历史
N/A —— 仓库尚未初始化，将以干净的 initial commit 发布，无历史泄露风险。

## 版权处置（关键）
第三方版权原文已通过 `.gitignore` 排除，不进入公开仓库：
- `Financial Results/`（富途财报 PDF 原文）
- `v2/source-docs/`（富途财报文本 + 牛牛社区业绩会原文/HTML）
- `v2-proposal/`（早期方案草稿）

公开仓库仅含：**看板代码、数据管线代码、从公开源提取的事实性数据（数字，非版权内容）、带来源URL的溯源信息、分析文档**。事实性数据（财务数字、账户数、客户资产）不受版权保护。

## 推荐操作
1. **[LOW]** 如需，添加 MIT LICENSE。
2. **[LOW]** 如面向协作，补 CONTRIBUTING.md / SECURITY.md。

无 CRITICAL/HIGH，可安全发布。
