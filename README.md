# threatbook-intel-skills

微步在线（ThreatBook）威胁情报查询 Skill，适用于 Claude Code / Ducc / OpenClaw 等 AI Agent 平台。通过浏览器自动化实现威胁情报查询、资产测绘和 X 语言高级搜索。

## 功能

- **威胁情报查询** — IP、域名、文件哈希
- **漏洞情报查询**
- **资产测绘** — 基于 X 语言高级搜索表达式
- **XGPT 对话**
- **自动化登录** — 微信扫码（推荐）、APP 扫码、密码登录

## 项目结构

```
.
├── .claude/skills/threatbook-intel/       # Claude Code / Ducc Skill
│   ├── SKILL.md                           # Skill 定义文件
│   ├── scripts/
│   │   └── threatbook_query.py            # pydoll 版查询脚本
│   └── references/
│       └── README.md                      # 技术参考文档
└── .openclaw/skills/threatbook-intel/     # OpenClaw Skill
    ├── SKILL.md                           # Skill 定义文件
    ├── scripts/
    │   └── threatbook_query.py            # browser 工具版查询脚本
    └── references/
        └── README.md                      # 技术参考文档
```

## 快速开始

### 在 Claude Code / Ducc 中使用

Skill 会被自动加载，直接对话即可：

```
> 查询 8.8.8.8 的威胁情报
> 查询域名 example.com
> 搜索 ip="1.1.1.1" && port="443"
```

### 通过命令行使用（pydoll 版）

需要 [uv](https://docs.astral.sh/uv/) 和 Chrome 浏览器。

```bash
# 查询 IP
uv run .claude/skills/threatbook-intel/scripts/threatbook_query.py -q 8.8.8.8

# 查询域名
uv run .claude/skills/threatbook-intel/scripts/threatbook_query.py -q example.com

# X 语言资产测绘搜索
uv run .claude/skills/threatbook-intel/scripts/threatbook_query.py -q 'ip="1.1.1.1" && port="80"'

# 输出到 JSON 文件
uv run .claude/skills/threatbook-intel/scripts/threatbook_query.py -q 8.8.8.8 -o result.json
```

## X 语言搜索语法

### 资产测绘

| 语法 | 说明 | 示例 |
|------|------|------|
| `ip` | IPv4 / C 段 | `ip="1.1.1.1"` `ip="1.1.1.1/24"` |
| `port` | 端口 | `port="443"` `port="80,443"` |
| `country` | 国家 | `country="中国"` |
| `city` | 城市 | `city="北京"` |
| `isp` | 运营商 | `isp="中国联通"` |
| `os` | 操作系统 | `os="windows"` |
| `asn` | ASN 编号 | `asn="15169"` |
| `host` | 主机名 | `host="localhost"` |

### 关键词搜索

| 语法 | 说明 | 示例 |
|------|------|------|
| `intitle` | 标题搜索 | `intitle=微步` |
| `intext` | 正文搜索 | `intext=海莲花` |
| `blog` | 博客搜索 | `blog=APT` |
| `x` | 社区搜索 | `x=溯源` |

### 运算符

- `=` 匹配 / `==` 精确匹配 / `!=` 剔除
- `&&` AND / `||` OR / `()` 优先级分组

### 组合示例

```
country="中国" && city="北京" && port="443"
intitle=报告 && intext=APT
```

## 登录说明

首次查询需要登录微步在线账号。工具会自动检测登录状态，未登录时引导微信扫码流程：

1. 自动导航到登录页面
2. 点击微信登录图标
3. 勾选隐私协议（二维码才会显示清晰）
4. 截图二维码供用户扫描
5. 持续监测登录状态，成功后自动继续查询

## 技术特性

- **Cloudflare 绕过** — pydoll 内置反检测机制
- **人性化模拟** — 随机延迟、模拟滚动
- **反检测配置** — 浏览器指纹伪造、WebRTC 泄露保护
- **非无头模式** — headless=False 降低被识别概率

## 依赖

- Python >= 3.10
- [uv](https://docs.astral.sh/uv/)（自动安装 pydoll-python）
- Chrome 浏览器
- 微步在线账号 + 微信（用于登录）

## 许可证

MIT License
