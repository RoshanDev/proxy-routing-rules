# 分流规则 · Clash Verge / Quantumult X / Shadowrocket

节点由各客户端独立订阅。本仓库只提供规则和按节点名筛选的策略，不提供代理服务器。首次使用先备份现有配置，确认有下表中的节点。

| 策略名 | 应选择的节点 | 服务 |
| --- | --- | --- |
| PH01 | 菲律宾 01 | ChatGPT、OpenAI |
| Taiwan02 | 台湾 02 | Claude、Gemini、Google、YouTube、GitHub、Cursor |
| US01 | 美国 01 | Meta、Instagram、Threads、Facebook、Messenger、WhatsApp、Muse、PayPal |

节点名不同需调整筛选表达式。手动检查三个组，避免停留在 REJECT。部分共享域名也会跟随服务分流，详见 [规则源](rules)。规则含 play.googleapis.com 拦截。仅按域名无法保证纯 IP 通话使用同一出口。

## Quantumult X

已有配置建议只换规则资源。

1. 在「策略」里建下表的三个组。已有同名组就编辑，避免重复。
2. 在「分流 → 规则资源」添加下面的地址。开启插入资源，策略偏好留空，启用更新。停用旧版同类资源，保留独立的国内直连、局域网、广告过滤和 FINAL。确认没有更早命中的同类规则。
3. 选用分流模式，在策略页选择表中节点。后续只需更新规则资源。

### 添加策略的两种界面

**有两个正则框的界面（推荐）**。类型用 `static`，图标和「需匹配的资源标签 - 正则」都留空。逐行创建，右列只填在「需匹配的节点标签 - 正则」中，不带反引号。下方「结果」应当只剩目标节点，点右上角 ✓ 保存。

| 策略名 | 需匹配的节点标签 - 正则 | 预期结果 |
| --- | --- | --- |
| Taiwan02 | `台湾 *02$` | 台湾 02 |
| US01 | `美国 *01$` | 美国 01 |
| PH01 | `菲律宾 *01$` | 菲律宾 01 |

**显示绿色加号的界面**。将默认的 Policy-数字改为上表中的策略名，图标留空，在「更多」里只点对应节点左边的绿色加号，确认它出现在「可引用」中，点 ✓。每个策略只选一个节点。两种方式任选其一。找不到节点时先检查节点订阅和实际节点名。出现多个同名节点时改用手选或用资源标签限定订阅。

也可编辑配置文件，在 `[policy]` 段补齐 [三行策略](https://raw.githubusercontent.com/RoshanDev/proxy-routing-rules/main/quantumult-x/policy.txt)。文本版含显式 reject 选项，首次需手动选节点。不要将整行配置填进正则框。

### 分流规则资源地址

以下链接用于「分流 → 规则资源」，不填在「策略」或「节点资源」里。

```
https://raw.githubusercontent.com/RoshanDev/proxy-routing-rules/main/quantumult-x/services.list
```

[可选精简完整配置](https://raw.githubusercontent.com/RoshanDev/proxy-routing-rules/main/quantumult-x/standard.conf) 适合新建配置。导入后需自己添加节点订阅。只换资源不会改变本地 UDP 和 DNS 设置。

## Shadowrocket

在「配置 → 添加配置」粘贴下面的地址，下载并使用配置。首页全局路由选「配置」。节点订阅保留在首页，在代理分组中核对三个节点。以后更新这份远程配置并确认当前使用的是新版。

```
https://raw.githubusercontent.com/RoshanDev/proxy-routing-rules/main/shadowrocket/standard.conf
```

两个精简完整配置均拦截 UDP/443，使用中国大陆 GeoIP 直连、其余流量 Taiwan02 的兜底策略。只含少量广告拦截规则。企业网络、专用 DNS、VPN 和原有例外请另行保留。首次测试可切回旧配置。

## Linux Clash Verge Rev

[通用脚本](https://raw.githubusercontent.com/RoshanDev/proxy-routing-rules/main/clash/Script.js) 适用于尚无自定义脚本、节点名称完全匹配的订阅。先在本地审阅，作为订阅扩展脚本使用并重新生成配置，运行模式选规则。不要覆盖已有的全局扩展脚本。已有自定义环境可仅合并 [分流数据](clash/routes.json)。脚本保留原有兜底，固定组缺少节点时仅允许 REJECT。

## 更新

编辑 routes.json 选择线路，编辑 rules/*.list 维护公共域名。运行 `python3 build.py` 生成所有客户端文件。检查差异后发布。不要提交节点、订阅链接、个人设置或内部域名。
