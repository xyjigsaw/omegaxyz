# OmegaXYZ 静态站点维护手册

这个仓库是 OmegaXYZ 从 WordPress 迁移后的静态站点。GitHub Actions 会自动构建静态页面并发布到 GitHub Pages；文章和页面的媒体文件放在 Cloudflare R2，通过 CDN 引用。

## 换机器后怎么开始

1. 准备一台有 `git` 和 `python3` 的机器。
2. 克隆仓库：

```bash
git clone git@github.com:xyjigsaw/omegaxyz.git
cd omegaxyz
```

如果当前机器没有 GitHub SSH key，可以先在 GitHub 加新的 deploy key，或临时使用 HTTPS clone。

3. 修改内容后可以选择本地预览：

```bash
python3 -m venv .cache/build-env
source .cache/build-env/bin/activate
python -m pip install -r requirements-build.txt
python3 scripts/build_site.py
python3 -m http.server 4173 --directory docs
```

打开 `http://127.0.0.1:4173/zh/`。

这一步不是发布必需步骤；正式发布会由 GitHub Actions 自动构建。

4. 提交并推送源文件：

```bash
git status
git add content
git commit -m "Add new post"
git push origin master
```

GitHub Actions 会在服务器上重新生成 `docs/`，然后部署到 GitHub Pages。日常写文章只需要提交 `content/` 中的正文和元数据；图片等媒体先上传到 R2，不提交原文件或本地生成的 `docs/`。如果构建后发现 `data/media-cdn.json` 有变化，Actions 会自动回写一个清单更新提交。

## 内容从哪里来

迁移后的 WordPress 数据保存在 `data/site.json`。这个文件已经提交到仓库，是换机器后完整重建旧文章、页面、评论、分类和标签的基础数据。日常新增文章放在 `content/`，例如：

- `content/extra_entries.json`：文章元数据
- `content/example.zh.html`：中文正文
- `content/example.en.html`：英文正文

媒体地址清单保存在 `data/media-cdn.json`。它只记录当前站点引用到的 `https://cdn.omegaxyz.com/...` URL，不包含真实图片文件，也不包含任何 Cloudflare 密钥。

`scripts/build_site.py` 会先读取 `data/site.json`，再合并 `content/extra_entries.json` 里的新文章。换机器后只要 clone 仓库，就可以直接构建完整站点。

## 写一篇新文章

推荐用 Markdown：复制 `content/posts/example.md` 到 `content/posts/你的文件名.md`，填写标题、日期和正文。英文译文写在同目录的 `你的文件名.en.md`，不必重复元数据。修改已发布的 Markdown 文章请直接编辑 `content/posts/archive/` 里的原文件，保留原日期和 slug。主稿缺标题或日期，或新稿与归档目录中的中文或英文文件重名，都会停止本次发布，不会替换线上站点。

独立页面（`type: page`）在「全部页面」按 **关于本站 → 内容导航 → 产品与支持** 展示。新页面默认归入「关于本站」；要换组，只需在主稿添加 `page_group: navigation` 或 `page_group: products`，也可显式写 `page_group: site`。HTML + JSON 方式使用同名字段。中英文共用分组，数量自动更新；组内按日期倒序，iOS 应用展墙固定在产品组首位。此字段不改变网址，也不属于文章分类或标签。

Markdown 默认是 `type: post`，网址为 `年/月/日/slug/`；写 `type: page` 是独立页面，默认网址为 `slug/`。两者都可以用 `url` 指定路径，不带语言前缀，不能与其他稿件、迁移页面或归档、搜索、分类等系统入口重名。发布日期和修改日期用 `YYYY-MM-DD`，可带 24 小时时间（如 `2026-12-01 14:30:00`）。分类、标签支持单值、逗号分隔或方括号列表。发布失败时先看 Actions 提示的稿件和字段，修改原稿后再推送；不需要删除线上文件。

正文可以直接使用带 `/zh/`、`/en/` 的正式网址、查询参数或章节锚点。只有能确定目标的旧站内容地址会转换到相应语言；不会因正文里出现某个网址就创建跳转页。也可以继续使用下面的 HTML + JSON 方式。

正文里的外部网页、CDN 原图、PDF 和视频链接会自动在新标签页打开，中英文一致；不需要在 Markdown 里手写 HTML。站内链接和章节锚点留在当前页，即使旧稿写了 `target="_blank"` 也会自动纠正。发布前会逐页检查这两种打开方式。

1. 在 `content/` 新建正文文件，例如：

```text
content/my-post.zh.html
content/my-post.en.html
```

正文直接写 HTML。图片可以用 `<figure>` 包起来：

```html
<figure>
  <img src="https://cdn.omegaxyz.com/2026/05/demo.png" alt="Demo">
  <figcaption>图片说明。</figcaption>
</figure>
```

2. 在 `content/extra_entries.json` 添加一条记录：

```json
{
  "id": 9001,
  "type": "post",
  "title_zh": "中文标题",
  "title_en": "English Title",
  "excerpt_zh": "中文摘要。",
  "excerpt_en": "English summary.",
  "content_zh_file": "content/my-post.zh.html",
  "content_en_file": "content/my-post.en.html",
  "date": "2026-05-29 00:00:00",
  "modified": "2026-05-29 00:00:00",
  "slug": "my-post",
  "url": "2026/05/29/my-post/",
  "categories": [
    {"name": "技术域", "slug": "tech"}
  ],
  "tags": [
    {"name": "人工智能", "slug": "ai"}
  ],
  "comments": [],
  "thumbnail": "https://cdn.omegaxyz.com/2026/05/demo.png"
}
```

注意：

- `id` 用一个没用过的新数字。
- `url` 决定最终链接，中文和英文分别生成到 `/zh/...` 和 `/en/...`。
- `thumbnail` 是首页最新文章的缩略图。
- 发布时 Actions 会在摘要中提醒超过 **150 KiB** 的新文章封面；未填 `thumbnail` 时检查首页使用的中文正文首图。只检查本站 CDN 或 CV 域名的图片，不重复检查已经发布的文章，也不检查独立页面。外站图片、网络超时或大小未知只作说明；这项检查不影响构建、上线或稿件归档。
- 文章自己的 `slug` 和 `url` 建议都写清楚，`slug` 建议只用小写英文、数字和连字符。
- 分类和标签必须写 `slug`，因为它决定分类页、标签页 URL 和前端过滤逻辑。
- 分类和标签的 `name_en` 不是必填；如果不写，系统会优先使用旧站内置映射，仍没有映射时会根据 `slug` 自动生成英文名。

## 纯正文与订阅

- 发布文章或正文型独立页面后，每个语言版本的网址末尾都有 `index.md`。只有文章在正文前后显示“打开 Markdown”和“复制 Markdown”；独立页面保留同样的正文地址，不展示按钮。不下载图片，保留其 CDN 地址、代码和 LaTeX；归档评论、Giscus 和访问统计不在导出范围内。无需手写或提交这些生成文件。
- 当前语言的搜索索引（`/zh/search-index.json`、`/en/search-index.json`）中，可导出的条目还有 `markdown` 地址。网页头部也声明对应 Markdown、RSS 和 Atom 链接。
- Agent 入口为 [llms.txt](https://omegaxyz.com/llms.txt)。每次构建均按发表日期倒序生成 [中文文章索引](https://omegaxyz.com/zh/articles.json) 和 [英文文章索引](https://omegaxyz.com/en/articles.json)，含摘要、日期、分类、标签、正文、Markdown 及另一语言的链接。独立页面仍使用搜索索引。这些文件不加入 sitemap，也不更改 robots 规则，普通读者打开网页时不会请求它们。
- 归档、分类和全站搜索共享分词规则，从产品目录和双语分类、标签自动学习词间空格。手机归档可切换分类和标签，展开查看更多。文章的公式排版和代码高亮依赖按正文自动选择，不用在稿件里声明。
- 本站隐私政策在 `content/privacy.zh.html` 和 `content/privacy.en.html`，服务有变动时请同步更新两版正文和 `content/extra_entries.json` 中的修改日期。各款应用另有独立政策。

「全部页面」中的 iOS 应用展墙位于 `/zh/apps/` 和 `/en/apps/`。两种语言共用 `content/app-gallery.json`。新增截图时，在对应 App 的 `screens` 数组追加一项，包含 `device`（iPad 或 iPhone）、`src`（相对 CDN 根目录的预览图路径）及 `zh`、`en`（图片说明）。可用 `original` 指向更高分辨率的原图。第一张是默认展示图，优先使用 iPad 横屏；其余图片在切换时才加载，序号自动生成。不要把图片提交到仓库。未来新增展品时，也应有对应的双语 `<key>-privacy/` 页面，并更新展墙在 `content/extra_entries.json` 的摘要。

更新 App 图标时，把新图上传到 CDN 的新路径，再修改 `content/app-gallery.json` 对应 App 的 `icon` 字段（相对 CDN 根目录，如 `2026/12/menu-bar-v2/menu-bar-icon.webp`）。首页产品、搜索直达和展墙共用这一项；省略时沿用 `2026/12/app-gallery/<key>-icon.webp`。介绍文章的 `thumbnail` 和正文图片仍在中英文稿件中维护。
- 中文：[RSS](https://omegaxyz.com/zh/rss.xml)、[Atom](https://omegaxyz.com/zh/atom.xml)；英文：[RSS](https://omegaxyz.com/en/rss.xml)、[Atom](https://omegaxyz.com/en/atom.xml)。页脚有当前语言的订阅入口。两种格式各提供最近发布或更新的 50 条摘要，链接回正式网页。搜索、文章列表、图谱和留言讨论不作为稿件推送。
- 修改正文、标题或摘要后，Actions 比较两种语言各自的内容指纹，自动更新变化的那一版。首次导入沿用原发表或修改时间；以后新增的旧日期稿也会进入更新流。文章按正式网址识别，同一网址的修改不会产生重复条目。RSS 保留原发表时间，Atom 区分发表与更新时间；阅读器是否把修订重新标为未读取决于客户端。
- `data/feed-state.json` 只保存公开路径、内容指纹和更新时间，由 Actions 自动维护，不要手动删除或编辑。样式修改、评论数量变化、草稿自动归档或无内容变化的重建不会刷新发文时间。

## 文章置顶

任何文章都可配置置顶，不修改真实发布日期。Markdown frontmatter 可写：

```yaml
pinned: true
pin_order: 0
```

`pin_order` 选填，数值越小越靠前；相同优先级按原日期倒序。取消置顶写 `pinned: false` 或移除该字段。双语伴随文件共用主文件元数据，自动归档后设置继续生效。

`content/extra_entries.json` 与 `data/site.json` 的文章记录也支持 JSON 字段 `"pinned": true`、`"pin_order": 0`。首页「最新笔记」与归档默认使用相同的置顶规则：置顶文章排在前面，其余文章按真实发布日期倒序。分类和标签列表保留置顶优先，首页随机模式仍随机抽取。

首页「页面」是分成「阅读与探索」「本站与作者」「交流与友链」三组的插图目录。九个入口等权展示，不需要加载图片或交互脚本。文章图谱、历年发文分布、建站时间线，以及留言和友链数量会在构建时从对应数据重新生成。精选入口和顺序由 `scripts/build_site.py` 的 `HOME_PAGE_ROUTES` 指定；调整入口时同步更新双语图注、`scripts/directory_art.py` 的插图和首页展示测试。新增页面不会自动挤进首页，但「全部页面」会按组自动收录。「关于我」是外链，不占站内页面数，也不进入站内搜索和 sitemap。

「全部页面」复用首页目录的插图，另外展示页面日期和摘要。「关于本站」先列网站历史、关于我，最后列本站隐私政策；其他页面自动排在中间。「产品与支持」仍以 iOS 应用展墙开头，独立于首页的精选顺序。新增独立页面即使没有专属插图，也会用默认的纸页插图上线，不需要准备图片。

首页「产品」不占用最新笔记的名额。三款 iOS 应用与 iOS 展墙共用 `content/app-gallery.json`；网页产品列在 `scripts/app_gallery.py` 的 `RESEARCH_PRODUCTS`，使用项目官方 Logo 和入口。DeepReport 保留旧版归档入口，不与 IdeaLens 共用首页地址。

搜索与首页共用产品目录。产品全名或至少两个连续字符都能匹配，不区分大小写、空格和连字符；每个命中产品只计一条，即使它同时提供官网和介绍文章入口。「全部」包含产品，也可以单独筛选「产品」。新增产品后随构建更新，无须维护第二份搜索清单。

首页和专用搜索页会从产品名、分类和标签的双语名称及别名（slug）中识别英文复合词。例如，搜索「Menu Bar」「menubar」或「menu-bar」时，产品、文章和页面的命中、排序及计数一致；「Machine Learning」和「machinelearning」同理。不需要另外登记这些拼写。

文章中的普通正文图片 `![图片说明](图片地址)` 可以直接点开，使用浏览器当前展示的图像文件，不会猜测更高清的地址。有单独原图时，仍支持 `[![图片说明](预览图地址)](原图地址)`（相同文件，或同目录 WordPress 缩略图如 `photo-300x200.jpg` 指向 `photo.jpg`）。鼠标、触摸或键盘第一次打开都先看全图，预览框跟随图片比例；再点图片才围绕所点的位置放大。指向网页的图片、下载链接、表情和已有控件不接管。关闭 JavaScript 时仍按原文展示与跳转。

搜索优先完整标题和连续短语，也支持用空格分隔、顺序不限的多个词，在标题、摘要、分类和标签中交叉匹配。文章结果显示发表年份。发布时文章正文的一至三级标题会获得独立链接，既有标题 ID 和旧目录编号仍可访问；标题旁可复制本节引用，`index.md` 开头也列出对应的网页章节链接。

新文章直接写章节标题即可：桌面侧栏和手机目录使用同一组章节，正文不用再加 `[toc]`。网页生成时会略去旧站的空目录组件和独立成段的目录占位符；手写链接清单和代码示例保留。文章、独立页面和文章列表共用分类与标签分组：每组只显示一次名称，有空间时并排，放不下时换行。分类和标签索引已由标题区分，因此每个入口只显示词名和数量。

## 图片和媒体怎么存放

- **Cloudflare R2**：文章和页面用到的正文图片、封面、截图、SVG 插图、音视频和下载附件都上传到 `omegaxyz-image`。这些文件不按大小区分，小图和缩略图也不提交到 GitHub。
- **GitHub**：只提交正文、媒体 URL、配置和站点代码。`public/assets/` 留给站点自身的 CSS、JavaScript 等界面资源，不放文章配图或附件。

1. 先把媒体上传到 R2。新文件可按 `YYYY/MM/文章-slug/文件名` 组织，例如 `2026/11/my-post/cover.webp`。替换已发布的媒体时使用新文件名，并更新引用，避免 CDN 继续返回旧文件。
2. 通过 `https://cdn.omegaxyz.com/` 加对象路径访问，确认能打开后再提交文章。不要把带凭据的链接或 R2 的 S3 API 地址写入正文。
3. 中英文正文在 Markdown 链接或 HTML 的 `src` / `href` 中使用完整 CDN URL；首页封面在主 Markdown 的 `thumbnail` 字段或 `content/extra_entries.json` 对应记录的 `thumbnail` 字段填写完整 CDN URL。

可以用 Cloudflare 控制台上传，也可以用脚本批量上传。先在本机设置 `CF_API_TOKEN` 和 `CF_ACCOUNT_ID`，只上传本次要发布的媒体目录：

```bash
python3 scripts/upload_r2.py \
  --root "$HOME/Pictures/my-post" \
  --prefix 2026/11/my-post \
  --account-id "$CF_ACCOUNT_ID" \
  --bucket omegaxyz-image
```

不要把 Cloudflare token、S3 key、`.cache/`、`.media/`、原始备份包、翻译缓存或上传缓存提交到 GitHub。`data/` 目录只保留迁移数据 `site.json` 和自动维护的 `media-cdn.json`、`feed-state.json`、`discussion-state.json`。

新文章引用 CDN 媒体时，不需要手动修改 `data/site.json` 或 `data/media-cdn.json`。前者是旧 WordPress 的迁移数据；后者由 GitHub Actions 扫描构建产物后自动更新。换机器写文章只需 clone 仓库，不需要下载已有媒体。若要在本地检查 CDN 清单，可以先构建再运行：

```bash
python3 scripts/build_site.py
python3 scripts/generate_media_manifest.py
```

这会扫描 `docs/`，更新 `data/media-cdn.json`。

## 分类和标签怎么注册

不需要手动注册页面。只要文章元数据里写了：

```json
"categories": [{"name": "自然语言处理", "name_en": "Natural Language Processing", "slug": "nlp"}],
"tags": [{"name": "大语言模型", "name_en": "Large Language Models", "slug": "llm"}]
```

构建时会自动生成：

- 分类索引：`/zh/categories/`、`/en/categories/`
- 标签索引：`/zh/tags/`、`/en/tags/`
- 分类专页：`/zh/category/nlp/`、`/en/category/nlp/`
- 标签专页：`/zh/tag/llm/`、`/en/tag/llm/`
- 文章归档页筛选按钮
- 分类页下方的标签筛选按钮
- 中英文搜索中的独立分类、标签结果：两种名称与 slug 均可查找，点击进入当前语言的专页。文章数和独立页面数在每次构建时重新统计，不需要手工维护。

首次使用新分类时，在主 Markdown 文件写 `categories: [科学计算|scientific-computing|Scientific Computing]`；以后其他文章写 `categories: [scientific-computing]` 即可。分类和标签分别按 slug 识别，同一篇重复填写同一 slug 只计一次；同一 slug 有多个明确的显示名时，以发布日期较新的明确名称为准。只改显示名不会拆成两个分类；改 slug 则是另一个分类。

推送到 master 并成功部署后，中英文分类专页、分类总览、归档筛选、站点地图及首页统计一起更新，不需手工登记。首页默认显示文章数最多的 6 个分类，“换一批”从所有有文章的分类中抽选。每篇文章在其所属的每个分类各计一次，但全站文章总数只加一。标签有自己的专页和筛选项，不参与地形。仅由独立页面使用的分类有专页，但没有文章山峰。

归档的「月度发文」按每篇文章的 `date` 自动汇总，不需要维护单独的统计表。年份括号内是当前关键词、分类或标签范围内的全年篇数；点击月份只筛选下方列表，不改变全年总数。按北京时间跨年后，再次打开归档就会出现新年份，尚未发文时显示 0。

首页背景和中英文分类总览的地形都根据当前文章生成。一座峰对应一个有文章的分类，高度按文章数相对于最大分类做对数缩放，不是固定像素数；新分类的首篇文章发布后就会出现新峰。取消最后一篇文章的分类后，该峰消失。首页的四维超立方体有 16 个顶点、32 条棱和 24 个半透明面，默认缓慢自转。拖动或用方向键可以旋转，暂停按钮可定格模型及背景。只有首页地形叠加波动。分类总览的峰高完全由文章数决定；自动渐变只影响颜色，可以单独暂停。桌面拖动、手机横拖或使用方向键可旋转视角；轻点山峰或名称进入对应分类，复位按钮返回初始视角。开启减少动态效果时，分类地形不自动变色，但仍能旋转和点选。离开首屏或切换到后台后停止绘制；开启减少动态效果、节省流量或无法使用 WebGL 时，首屏使用静态线框。普通文章页不加载 Three.js。

分类总览的年份滑轨默认停在最新发文年份。回看历史时，每座峰只计截至该年的文章；同一视口下山峰的位置、相机标尺与最新视图一致。轻点峰或分类可查看当时已有的文章；没开 WebGL 也可使用滑轨和排行。

首页底部的**文章关联图谱**（`/zh/article-graph/`、`/en/article-graph/`）每次发布时重建。每篇文章一个节点，中英文不重复计数。文章按其所属分类中篇数最少的那个分配角度扇区，轨道由内向外对应发表年份；橙色弧线显示选中文章的关联；按其他所属分类筛选时也能找到这篇文章。每个共同分类或标签贡献“1 / 使用它的文章数”的关联权重，选取前五篇，平分时优先发表日期相近者。没有共同主题的文章保留为独立节点。布局使用随站点分发的 D3 Hierarchy 与 Three.js，普通文章页不额外加载图谱数据。新文章不需要手工指定坐标或连线。

英文分类/标签名不需要再手动改脚本。构建时会按这个优先级自动决定英文显示名：

1. 文章元数据里的 `name_en` 或 `label_en`
2. 旧站内置映射
3. 根据 slug 自动生成，例如 `large-language-model` 会显示为 `Large Language Model`

所以新增分类或标签时，`slug` 要写，`name_en` 可省。推荐写法是 `name`、`name_en` 和 `slug` 都写；偷懒时可以只写 `name` 和 `slug`。

## 构建逻辑摘要

`public/robots.txt` 是源站的爬虫规则，允许百度和 Google 搜索，保留其他已配置的爬虫限制。Cloudflare 的托管 robots.txt 可能在它前面追加规则。修改后要检查主域名实际返回的 `https://omegaxyz.com/robots.txt`，不只看仓库。如果百度同时出现 `Disallow: /` 和 `Allow: /`，应在 Cloudflare 的域名设置中停止同步冲突的 robots 规则，并检查 AI Crawl Control 是否单独拦截 Baiduspider；不需要关闭整站防护。

构建后运行 `python3 scripts/check_site_indexes.py` 可以检查 sitemap、规范地址、中英文互链、搜索索引和源站爬虫规则；GitHub Actions 发布前也会自动执行。

每次发布前，浏览器会按**本次构建的 sitemap 加上 404 页**逐页检查，不需要为新文章、独立页面、分类或标签手工添加网址。每页分别检查 390、669、1280 像素宽度下有无横向溢出，再按模板核对正文、目录锚点、推荐区位置、站点生成的链接和资源。此外还有单独的交互测试。构建、索引或浏览器检查不通过，就不部署这次更新。

普通文章和独立页面共用窄屏「浏览」菜单；404 保留简版导航。搜索结果自动使用索引里的发布日期与摘要，不需另写手机版摘要。文章模板会在手机矮横屏（含 Duo 内屏横屏）收紧标题、分类标签和工具栏间距，正文不因此缩小；无需在稿件里加开关。发布检查会核对中英文文章使用了该模板，并从本次索引选取文章做横屏浏览器测试，同时检查菜单和搜索结果。

在 GitHub Actions 对应运行的 Artifacts 中下载 `reader-audit-运行次数`，可以按网址查看结果。通过 Markdown 或 `extra_entries.json` 写的正文里，缺失的站内页面会阻止发布。旧站迁来的正文和读者评论中的失效链接、可能缺少说明的图片和需要确认的段落仅列为编辑提示，不删改原文。布局测试隔离第三方脚本；部署后另从公网抽查一张 CDN 图片，不逐一请求全部外站资源。

换机器后不用在本地测试才能发文。要复现发布检查，在本地构建完成后运行 `npm ci`、`npx playwright install chromium` 和 `python3 scripts/check_browser.py`；最后一步会自动启动并关闭预览。需要保存报告时设置 `SITE_AUDIT_REPORT` 为输出文件路径。

- `scripts/build_site.py` 读取 `data/site.json`
- 合并 `content/extra_entries.json`
- 复制 `public/` 到 `docs/`
- 生成中英文首页、文章页、页面索引、归档页、分类页、标签页、搜索索引、sitemap、robots 和 CNAME
- `scripts/generate_media_manifest.py` 从生成后的 `docs/` 扫描 Cloudflare CDN 媒体 URL 清单

`master` 上的改动会触发 GitHub Actions（仅修改根目录 README 除外）。日常发稿不用本地构建，不提交 `docs/`。确认一次发布成功，请看同一次运行的三个任务：

1. **build**：验证稿件和保留路径，构建双语页面、媒体清单和订阅，检查全站布局、交互及归档评论的编号和顺序。不要用 `feed/`、`comments/`、旧工具地址或其他系统入口做 page 的网址。
2. **deploy**：只把通过检查、未被新稿取代的版本发往 Pages。后续的纯 README 修改不会阻断在途发布。
3. **verify-and-archive**：从 `omegaxyz.com` 核对发布版本、中英文首页、站点地图、主脚本、样式表、Agent 索引、Markdown、RSS/Atom、旧订阅和评论锚点。对比前后正文状态，每个语言最多抽查 6 个新增或修改的页面（包括旧文）的版本标记和规范网址。验收通过才归档新稿并回写订阅状态、CDN 清单和公开的讨论计数与编号。如无需回写，不产生机器人提交。

评论数随正常发布更新，不单独安排定时任务。需要检查图片时，可在 Actions 手动运行 **Check article images**，检查外站图片并抽查一批本站 CDN 图片。检查只读，不提交文件，也不触发部署。

如果最后两步遇到临时故障，在该次运行选择 **Re-run failed jobs**。7 天内会复用对应构建产物；过期后，从当前 `master` 手动运行整个工作流。已经归档的稿件不会重复移动；中途出现新稿时，旧任务不会覆盖新稿。修改已发布文章的正文或译文后，那一版的 Atom、站点地图和文章结构化信息使用同一修改日期。

信号页始终发布，不再设临时备案开关。大陆或无法确认地区时不加载 Giscus；境外按原规则加载。中英文共用讨论，有已知编号时直接打开具体 Discussion；没有讨论才使用搜索入口。`data/discussion-state.json` 仅含公开文章路径、评论数和讨论编号，API 临时不可用时沿用上次快照。

### WordPress 历史链接

构建会从已发布条目的原始 ID 生成旧文章和页面的跳转。浏览器访问 `/?p=…`、`/?page_id=…` 或 `/?s=…` 时沿用当前语言；无语言前缀的旧文章路径保留查询参数和 `#comment-…`。旧评论仍归属于原文章，不会写入 Giscus。

- `/feed/` 和 `/feed/rss2/` 返回中文 RSS 的完整 XML；`/feed/atom/` 返回 Atom。`/comments/feed/` 和 `/comments/rss.xml` 提供最新 50 条公开归档评论，不包含 GitHub Discussions。订阅器若严格检查响应类型，请使用 `/zh/rss.xml`、`/zh/atom.xml` 或 `/comments/rss.xml`。
- 文章和缩略图构建时直接引用 CDN。GitHub Pages 的 404 页能帮助读者打开旧图片地址，但不能代替外站图片嵌入所需的 HTTP 跳转。主域名应在 Cloudflare 的 **Rules → Redirect Rules → Single Redirect** 配置通配规则：来源 `http*://omegaxyz.com/wp-content/uploads/*`，目标 `https://cdn.omegaxyz.com/${2}`，301，保留查询参数。若使用 `www`，为该主机配置同样规则。不要在仓库保存凭据，也不需要把图片放到 GitHub。
