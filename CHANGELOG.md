# Changelog

## [0.0.4] - 2027-01-02

### Changed

- 47 个平台的命令行选项统一使用 `Annotated` 声明，共用 `--format` 定义。选项名称、默认值和帮助文本保持不变。
- Typer 最低版本为 0.9.0。直接调用平台的 `main()` 时，省略的参数将使用实际默认值。

## [0.0.3] - 2027-01-02

### Fixed

- 贴吧热议榜使用独立的 SSL 上下文，避免部分节点的 TLS 握手超时，保留证书和主机名校验。
- 腾讯新闻缺少发布时间时保留榜单条目，时间字段返回 `None`。

### Changed

- HTTP 工具的连接超时为 5 秒，单次请求总超时为 10 秒。HTTP 4xx 和 5xx 响应会在解析前抛出 `aiohttp.ClientResponseError`。

## [0.0.2] - 2026-03-22

### Added

- 新增今日头条热榜平台

### Fixed

- 修复 Python 3.10 兼容性问题，要求 Python 3.11+
- 修复缺失的 feedparser 依赖

## [0.0.1] - 2026-03-22

### Added

- 多平台热榜数据获取，聚合国内外主流资讯、社区、视频等平台
- 统一 CLI 接口：`hotboard <platform>`
- `hotboard list` 命令列出所有平台
- JSON 和 Markdown 输出格式
- 自动发现平台，无需手动注册
