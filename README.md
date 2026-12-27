# AI 模型价格与免费额度聚合站

面向中文开发者的 AI API 价格、免费额度与厂商活动查询站。
不只比单价，还写清绑卡、实名、重置周期、国内可用性这些真实限制。

## 功能

- **厂商活动**：新用户赠额、限时免费、折扣、公测；带截止日倒计时，过期自动标记
- **免费额度精选**：20 家平台（含无免费层标注），从 `data/free-tiers.json` 动态渲染，每条标注核对日期与真实限制
- **平台 SEO 页**：`free/<slug>.html` 每家一页（如「智谱 GLM 免费额度」），由 `scripts/build_pages.py` 生成，含 sitemap.xml
- **模型价格表**：打开页面时实时拉取 OpenRouter 公开 models 接口，可搜索、只看免费、便宜优先
- **月成本计算器**：场景预设 + 可改汇率，价格表实时重算人民币月成本

## 结构

```
index.html                  单文件静态站（无后端、无数据库）
data/activities.json        厂商活动数据（人工核对官方来源后录入）
data/free-tiers.json        长期免费额度数据
scripts/check_activities.py 活动巡检：即将截止/已过期/字段缺失检查
scripts/build_pages.py      生成 free/ 平台页与 sitemap.xml
free/                       生成的平台 SEO 页（勿手改，改 data 后重跑脚本）
sitemap.xml                 站点地图
.github/workflows/pages.yml GitHub Pages 自动部署
```

## 活动收集机制

- 来源只认官方：定价/活动页、官方博客公告、官方社媒；加用户投稿
- 流程：巡检发现变化 → 候选进待核队列 → 人工核对官方来源后录入 `data/activities.json`
- 每条必填：厂商、类型、额度、领取条件、截止日、官方链接、核对日期
- 生命周期：进行中 → 剩 3 天「即将截止」→ 过期下线归档
- 红线：不收来路不明的中转站推广；条件写不清的宁可不上

## 本地运行

```bash
python3 -m http.server 8080   # 打开 http://localhost:8080
python3 scripts/check_activities.py
python3 scripts/build_pages.py   # 改 data/free-tiers.json 后重新生成平台页
```

## 部署

- GitHub Pages：推到 main 自动部署（需在仓库 Settings → Pages 选 GitHub Actions）
- 自有小服务器：把目录放进 Nginx/Caddy 站点根目录，前面套 Cloudflare CDN

## 路线图

- [x] 免费额度补到 20 家（智谱、硅基流动、DeepSeek、百炼、火山、Kimi 等，含无免费层标注）
- [x] 静态生成单平台页（free/）+ sitemap.xml，吃长尾 SEO
- [ ] 单模型页 / A vs B 对比页
- [ ] 价格变动日志 + 活动归档页
- [ ] 活动投稿入口与价格变动订阅（RSS/邮件）

数据以各平台官方页面为准，本站只做信息聚合，不转售 API。
