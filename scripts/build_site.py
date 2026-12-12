#!/usr/bin/env python3
import hashlib
import html
import json
import math
import os
import re
import shutil
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qsl, quote, unquote, urlencode, urljoin, urlparse
from urllib.request import Request, urlopen
from article_graph import build_graph
from app_gallery import gallery_body, gallery_strip, product_shortcuts, products, shot_dialog
from article_sections import add_sections
from archive_posts import archive_plan, is_post
from directory_art import directory_art
import syndication


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/site.json"
EXTRA_ENTRIES = ROOT / "content/extra_entries.json"
POSTS_DIR = ROOT / "content/posts"        # drop a .md here -> a page is generated
PUBLIC = ROOT / "public"
OUT = ROOT / "docs"
CDN = "https://cdn.omegaxyz.com"
SITE_URL = "https://omegaxyz.com"
ASSET_VERSION = "20261212-readers"
ABOUT_URL = "https://cv.omegaxyz.com/"
HOME_PAGE_ROUTES = (
    ("阅读与探索", "Reading & Discovery", ("article-graph", "archive", "apps")),
    ("本站与作者", "Site & Author", ("webhistory", "about", "privacy")),
    ("交流与友链", "Community", ("comment", "friends", "makefriends")),
)
SITE_START_DATE = "2017-04-18"
SITE_TIMEZONE = timezone(timedelta(hours=8))
LOGO_URL = CDN + "/2017/11/cropped-omegaxyzlogo.jpg"
HOME_LOGO_URL = CDN + "/2020/01/AI-GIF.gif"
NAV_LOGO_URL = CDN + "/2026/12/brand/nav-logo-180-v1.webp"
FAVICON_URL = CDN + "/2020/02/omegaxyz-logo-100.png"
GITHUB_URL = "https://github.com/xyjigsaw"
GISCUS_REPO_OWNER = "xyjigsaw"
GISCUS_REPO_NAME = "omegaxyz"
SIGNAL_DISCUSSION_URL = "https://github.com/xyjigsaw/omegaxyz/discussions/5"
GISCUS_CATEGORY_ID = "DIC_kwDOSpZVLs4C-SeJ"
GITHUB_ICON = (
    '<svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true" focusable="false">'
    '<path fill="currentColor" fill-rule="evenodd" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 '
    "5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13"
    "-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07"
    "-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82"
    ".64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 "
    "1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38"
    'A8.01 8.01 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'
)
SOURCE_HOSTS = {"omegaxyz.com", "www.omegaxyz.com", "en.omegaxyz.com"}
SHOW_COMMENT_IP_CARD = True
EXCLUDE_PAGE_SLUGS = {
    "ai-ml-navigator", "web-running", "js_game", "regular_expression",
    "caculator", "onlinetools", "lab", "hello-world", "acknowledgement",
    "hexconvert", "resource", "resource_software",
}
RETIRED_LINKS = {
    "/idaily/": "2017/06/15/javascriptrunningtime/",
    "/resource/resource_software/": "2017/08/03/releasespacewindows/",
    "/mypage/wallpaper/": "2017/08/27/bingwallpaper/",
    "/onlinetools/regular_expression/": "2017/12/07/html_re/",
}
PAGE_TITLE_EN_OVERRIDE = {
    "makefriends": "Friend Link Application",
    "comment": "Signal",
}
PAGE_TITLE_ZH_OVERRIDE = {
    "makefriends": "友链申请",
    "comment": "信号",
    "friends": "友情链接",
}

PAGE_GROUPS = {
    "site": {"zh": "关于本站", "en": "About the Site"},
    "navigation": {"zh": "内容导航", "en": "Content Navigation"},
    "products": {"zh": "产品与支持", "en": "Products & Support"},
}
PAGE_ROUTE_GROUPS = {
    **dict.fromkeys(("archive", "article-graph", "python_navigator", "evolutionary-algorithm-navigator"), "navigation"),
    **dict.fromkeys(("apps", "civ-globe-privacy", "menu-bar-privacy", "idevtools-privacy"), "products"),
}
PAGE_DIRECTORY_ORDER = {
    "site": {"webhistory": -2, ABOUT_URL: -1, "privacy": 1},
    "products": {"apps": -1},
}

FOOTER_LINKS = [
    ("AI研习社", "https://www.yanxishe.com/"),
    ("雷锋网", "https://www.leiphone.com/"),
    ("ChainOE", "https://chainoe.com/"),
    ("Oldpan", "http://www.oldpan.me/"),
    ("OhYee", "https://www.oyohyee.com/"),
    ("科学空间", "https://kexue.fm/"),
    ("谭升的博客", "https://face2ai.com/"),
    ("米虫", "https://www.mebugs.com/"),
    ("StriveZ", "https://www.strivezs.com/"),
    ("AI柠檬", "https://blog.ailemon.me/"),
    ("Python实用宝典", "https://pythondict.com/"),
    ("宇宙湾", "https://yuzhouwan.com/"),
    ("cvosRobot", "http://blog.cvosrobot.com/"),
]

FRIEND_LINKS = [
    ("站点", "AI研习社", "https://www.yanxishe.com/", "https://omegaxyz.com/wp-content/uploads/2020/06/yanxishe2.jpg"),
    ("站点", "雷锋网", "https://www.leiphone.com/", "https://omegaxyz.com/wp-content/uploads/2020/06/leiphone-x.png"),
    ("站点", "ChainOE", "https://chainoe.com/", "https://omegaxyz.com/wp-content/uploads/2022/03/chineOE-e1648304685858.png"),
    ("个人博客", "米虫博客", "http://www.mebugs.com/", "https://omegaxyz.com/wp-content/uploads/2018/04/mebugs.jpg"),
    ("个人博客", "AI柠檬", "https://blog.ailemon.net/", "https://omegaxyz.com/wp-content/uploads/2018/01/machinelearningicon.jpg"),
    ("个人博客", "hannlp", "https://hannlp.github.io/", "https://omegaxyz.com/wp-content/uploads/2018/01/machinelearningicon.jpg"),
    ("个人博客", "StriveZ的博客", "http://www.strivezs.com/", "https://omegaxyz.com/wp-content/uploads/2018/03/striveZ.jpg"),
    ("个人博客", "Oldpan的个人博客", "http://www.oldpan.me/", "https://omegaxyz.com/wp-content/uploads/2018/01/machinelearningicon.jpg"),
    ("个人博客", "itsNekoDeng", "https://nekodeng.gitee.io/", "https://omegaxyz.com/wp-content/uploads/2020/11/nekoDeng.jpg"),
    ("个人博客", "Python实用宝典", "https://pythondict.com/", "https://omegaxyz.com/wp-content/uploads/2020/05/Pythondict.jpg"),
    ("个人博客", "九陌斋", "https://blog.jiumoz.com", "https://omegaxyz.com/wp-content/uploads/2023/04/jiumoz.png"),
    ("个人博客", "科学空间", "https://kexue.fm", "https://omegaxyz.com/wp-content/uploads/2023/12/bojone.png"),
    ("个人博客", "枫糖", "https://blog.maplesugar.top", "https://omegaxyz.com/wp-content/uploads/2019/08/maple-leaf-avatar.jpg"),
    ("个人博客", "Kitcham 的归墟", "https://blog.uiharu.top/", "https://omegaxyz.com/wp-content/uploads/2020/09/Kitcham.png"),
    ("个人博客", "碎言博客", "https://suiyan.cc/", "https://omegaxyz.com/wp-content/uploads/2023/05/suiyan.jpeg"),
    ("个人博客", "海纪元", "https://www.seayj.cn/", "https://omegaxyz.com/wp-content/uploads/2024/10/SeaEpoch.png"),
    ("个人博客", "cvosrobot", "http://blog.cvosrobot.com/", "https://omegaxyz.com/wp-content/uploads/2020/05/cvosrobot.png"),
    ("个人博客", "宇宙湾", "https://yuzhouwan.com/", "https://omegaxyz.com/wp-content/uploads/2020/01/yuzhouwan.png"),
    ("个人博客", "星萌亦派", "https://meta-sns.com/", "https://omegaxyz.com/wp-content/uploads/2023/08/lincoin.png"),
    ("个人博客", "mmuaa", "https://www.mmuaa.com/", "https://omegaxyz.com/wp-content/uploads/2019/07/T19vXDXmNbXXXXXXXX.jpg"),
    ("个人博客", "谭升的博客", "https://face2ai.com", "https://omegaxyz.com/wp-content/uploads/2018/10/tansheng.png"),
    ("个人博客", "OhYee", "https://www.oyohyee.com/", "https://omegaxyz.com/wp-content/uploads/2020/02/oyohyee.png"),
    ("退休", "yoko blog", "", "https://omegaxyz.com/wp-content/uploads/2019/08/default_avatar.jpg"),
    ("退休", "shawnluo", "", "https://omegaxyz.com/wp-content/uploads/2018/06/shawnluo.png"),
    ("退休", "人工智能网", "", "https://omegaxyz.com/wp-content/uploads/2018/01/machinelearningicon.jpg"),
    ("退休", "Python爱好者", "", "https://omegaxyz.com/wp-content/uploads/2020/03/codingdogzxg.jpg"),
]

I18N = {
    "zh": {
        "tagline": "徐奕的专栏",
        "skip": "跳到正文",
        "message": "信号",
        "tab_latest": "最新",
        "tab_random": "随机",
        "shuffle_topics": "换一批",
        "home": "主页",
        "archive": "文章",
        "pages": "页面",
        "categories": "分类",
        "about": "关于",
        "tags": "标签",
        "search": "搜索",
        "latest": "最新笔记",
        "latest_desc": "近期更新与长期整理的技术、研究和知识工程笔记。",
        "featured": "知识结构",
        "comments": "评论",
        "archived_comments": "归档评论",
        "pinned": "置顶",
        "pinned_first": "置顶优先",
        "toc": "目录",
        "related": "相似文章",
        "all_posts": "全部文章",
        "all_pages": "全部页面",
        "language": "English",
        "search_placeholder": "搜索文章、页面、分类、标签和产品…",
        "explore": "探索知识库",
        "intro": "OmegaXYZ",
        "archive_search_placeholder": "搜索标题、摘要、标签...",
        "sort": "排序",
        "sort_newest": "最新优先",
        "sort_oldest": "最早优先",
        "sort_comments": "评论最多",
        "sort_title": "标题 A-Z",
        "filter_all": "全部",
        "results": "篇文章",
        "no_results": "没有匹配的文章",
        "filter_by_tag": "按标签筛选",
        "code_license": "原创代码：Apache 2.0 授权",
        "article_license": "原创文章：BY-NC-SA 4.0 授权",
        "footer_runtime": "网站自 {start} 起已运行 {days} 天",
        "footer_copyright": "Copyright © 2026 OmegaXYZ 版权所有 转载请注明出处",
        "footer_icp": "沪ICP备2026023114号",
        "footer_business": "商业合作",
        "privacy": "隐私政策",
        "sitemap": "站点地图",
        "footer_more_friends": "更多(非首页友链)...",
        "comment_ip_title": "访客 IP",
        "comment_ip_loading": "正在识别你的 IP 与国家/地区...",
        "comment_ip_unavailable": "暂时无法识别 IP 与国家/地区。",
        "comment_ip_note": "该信息仅用于展示你当前访问环境。",
        "comment_mainland_title": "本站不提供评论服务",
        "comment_mainland_text": "当前访问环境下不展示站内评论模块。你可以前往对应的 GitHub Discussion 留言。",
        "comment_mainland_link": "前往 GitHub Discussion",
    },
    "en": {
        "tagline": "Yi Xu's column",
        "skip": "Skip to content",
        "message": "Signal",
        "tab_latest": "Latest",
        "tab_random": "Shuffle",
        "shuffle_topics": "Shuffle",
        "home": "Home",
        "archive": "Archive",
        "pages": "Pages",
        "categories": "Categories",
        "about": "About",
        "tags": "Tags",
        "search": "Search",
        "latest": "Latest Notes",
        "latest_desc": "Recent updates and long-running notes on engineering, research, and knowledge systems.",
        "featured": "Knowledge Map",
        "comments": "Comments",
        "archived_comments": "Archived Comments",
        "pinned": "Pinned",
        "pinned_first": "Pinned first",
        "toc": "Contents",
        "related": "Related articles",
        "all_posts": "All Posts",
        "all_pages": "All Pages",
        "language": "中文",
        "search_placeholder": "Search posts, pages, topics and products…",
        "explore": "Explore the archive",
        "intro": "OmegaXYZ",
        "archive_search_placeholder": "Search titles, summaries, and tags...",
        "sort": "Sort",
        "sort_newest": "Newest",
        "sort_oldest": "Oldest",
        "sort_comments": "Most commented",
        "sort_title": "Title A-Z",
        "filter_all": "All",
        "results": "posts",
        "no_results": "No matching posts",
        "filter_by_tag": "Filter by tag",
        "code_license": "Original code: Apache 2.0",
        "article_license": "Original articles: BY-NC-SA 4.0",
        "footer_runtime": "{days} days online since {start}",
        "footer_copyright": "Copyright © 2026 OmegaXYZ. Please cite the source when reposting.",
        "footer_icp": "沪ICP备2026023114号",
        "footer_business": "Business",
        "privacy": "Privacy Policy",
        "sitemap": "Sitemap",
        "footer_more_friends": "More friends...",
        "comment_ip_title": "Visitor IP",
        "comment_ip_loading": "Detecting your IP and country/region...",
        "comment_ip_unavailable": "IP and country/region are temporarily unavailable.",
        "comment_ip_note": "This is only used to show your current access environment.",
        "comment_mainland_title": "On-site comments are unavailable",
        "comment_mainland_text": "The embedded comment module is not shown for your current access environment. Please leave a message in the corresponding GitHub Discussion.",
        "comment_mainland_link": "Open GitHub Discussion",
    },
}

TERM_EN = {
    "tech": "Technology",
    "machine-learning": "Machine Learning",
    "deep-learning": "Deep Learning",
    "nlp": "Natural Language Processing",
    "algorithm": "Algorithms",
    "database": "Databases",
    "data-structure": "Data Structures",
    "evolutionary-algorithm": "Evolutionary Algorithms",
    "math": "Mathematics",
    "programming": "Programming",
    "高级语言": "Programming Languages",
    "机器学习": "Machine Learning",
    "三体": "The Three-Body Problem",
    "元胞自动机": "Cellular Automata",
    "mpi并行": "MPI Parallel Computing",
    "python": "Python",
    "c": "C",
    "c-2": "C++",  # Keep the original WordPress tag URL.
    "cpp": "C++",
    "cc": "C & C++",
    "os": "OS",
    "cg": "CG",
    "java": "Java",
    "linux": "Linux",
    "matlab": "MATLAB",
    "ideas": "Ideas",
    "software-engineering": "Software Engineering",
    "knowledge-graph": "Knowledge Graphs",
    "programmer": "Developer Life",
    "life": "Life",
    "essay": "Essays",
    "trans": "Reposts",
    "tools": "Tools",
    "web": "Web",
    "game": "Games",
    "ai": "Artificial Intelligence",
    "llm": "Large Language Models",
    "academic-big-data": "Academic Big Data",
    "idea-generation": "Idea Generation",
    "deepreport": "DeepReport",
}


def load_site():
    site = json.loads(DATA.read_text(encoding="utf-8"))
    extras = load_extra_entries() + load_markdown_entries()
    owners = {entry["url"].strip("/").casefold(): f"{DATA}: {entry['url']}" for entry in site["entries"]}
    for entry in extras:
        source = entry.pop("_source")
        url = entry.get("url", "").removeprefix("/").removesuffix("/")
        parts = url.split("/")
        if (not all(re.fullmatch(r"[\w~+-]+", part) for part in parts)
                or parts[0].casefold() in {"zh", "en", "assets", "archive", "search", "pages", "categories", "tags",
                                           "category", "tag", "cname", "feed", "comments", "wp-content"}
                or "/" + url.casefold() + "/" in RETIRED_LINKS):
            raise ValueError(f"{source}: invalid or reserved URL: {entry.get('url')!r}")
        if url.casefold() in owners:
            raise ValueError(f"{source}: duplicate URL {url}/; already owned by {owners[url.casefold()]}")
        owners[url.casefold()] = source
        if entry.get("type") not in {"page", "post"}:
            raise ValueError(f"{source}: type must be post or page")
        if "page_group" in entry and (entry["type"] != "page" or not isinstance(entry["page_group"], str)
                                      or entry["page_group"] not in PAGE_GROUPS):
            raise ValueError(f"{source}: page_group is only for pages; expected one of {', '.join(PAGE_GROUPS)}")
        if entry["type"] == "page" and entry["slug"] in EXCLUDE_PAGE_SLUGS:
            raise ValueError(f"{source}: reserved retired page slug: {entry['slug']}")
        for kind in ("tags", "categories"):
            for term in entry.get(kind, []):
                if not re.fullmatch(r"[\w~+-]+", term["slug"]):
                    raise ValueError(f"{source}: invalid {kind} slug: {term['slug']!r}")
        entry["url"] = url + "/"
        entry["_authored"] = True
    site["entries"] = extras + site["entries"]
    site["entries"] = [
        entry for entry in site["entries"]
        if not (entry.get("type") == "page" and entry.get("slug") in EXCLUDE_PAGE_SLUGS)
    ]
    for entry in site["entries"]:
        page_key = entry["url"].strip("/") if entry.get("type") == "page" else ""
        override = PAGE_TITLE_ZH_OVERRIDE.get(page_key)
        if override:
            entry["title_zh"] = override
        override = PAGE_TITLE_EN_OVERRIDE.get(page_key)
        if override:
            entry["title_en"] = override
        if page_key == "makefriends":
            entry["excerpt_zh"] = "欢迎交换友情链接。请先添加 OmegaXYZ 链接，再在评论区提交站点信息。"
            entry["excerpt_en"] = "Friend link exchange for independent blogs and technical sites. Please add OmegaXYZ first, then submit your site details in the comments."
        # Strip the stray WordPress [latexpage] shortcode wherever it leaked.
        for field in ("excerpt_zh", "excerpt_en", "title_zh", "title_en"):
            if entry.get(field):
                entry[field] = re.sub(r"\[latexpage\]\s*", "", entry[field], flags=re.I).strip()
    normalize_taxonomy(site["entries"])
    annotate_comment_counts(site["entries"])
    site["entries"].sort(key=lambda entry: entry.get("date", ""), reverse=True)
    site["summary"] = build_summary(site["entries"])
    return site


def giscus_term_for_entry(entry):
    return entry.get("url", "").strip("/") + "/"


def fetch_giscus_discussions():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        return None
    query = """
    query($owner: String!, $name: String!, $categoryId: ID!, $after: String) {
      repository(owner: $owner, name: $name) {
        discussions(first: 100, after: $after, categoryId: $categoryId, orderBy: {field: UPDATED_AT, direction: DESC}) {
          pageInfo { hasNextPage endCursor }
          nodes { title number comments { totalCount } }
        }
      }
    }
    """
    counts = {}
    after = None
    try:
        while True:
            payload = json.dumps({
                "query": query,
                "variables": {
                    "owner": GISCUS_REPO_OWNER,
                    "name": GISCUS_REPO_NAME,
                    "categoryId": GISCUS_CATEGORY_ID,
                    "after": after,
                },
            }).encode("utf-8")
            request = Request(
                "https://api.github.com/graphql",
                data=payload,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                    "Accept": "application/vnd.github+json",
                },
            )
            with urlopen(request, timeout=20) as response:
                result = json.loads(response.read().decode("utf-8"))
            if result.get("errors"):
                print("  giscus counts skipped:", result["errors"][0].get("message", "GraphQL error"))
                return None
            discussions = result["data"]["repository"]["discussions"]
            for node in discussions.get("nodes") or []:
                title = (node.get("title") or "").strip()
                if title:
                    counts.setdefault(title, {"count": int(node["comments"]["totalCount"]), "number": int(node["number"])})
            page = discussions.get("pageInfo") or {}
            if not page.get("hasNextPage"):
                break
            after = page.get("endCursor")
        if counts:
            print(f"  giscus counts: {len(counts)} discussions")
    except Exception as exc:
        print(f"  giscus counts skipped: {exc}")
        return None
    return counts


def annotate_comment_counts(entries):
    cache = ROOT / "data/discussion-state.json"
    discussions = fetch_giscus_discussions()
    if discussions is None:
        if not cache.exists() and os.environ.get("GITHUB_TOKEN") and os.environ.get("WRITE_FEED_STATE") == "1":
            raise ValueError("Cannot read GitHub Discussions and no previous public snapshot is available")
        discussions = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    elif os.environ.get("WRITE_FEED_STATE") == "1":
        terms = {giscus_term_for_entry(e) for e in entries}
        write(cache, json.dumps({k: v for k, v in discussions.items() if k in terms}, ensure_ascii=False,
                                sort_keys=True, indent=2) + "\n")
    for entry in entries:
        archived = len(entry.get("comments", []))
        discussion = discussions.get(giscus_term_for_entry(entry), {})
        giscus = discussion.get("count", 0)
        if discussion.get("number"):
            entry["_discussion_url"] = f'https://github.com/xyjigsaw/omegaxyz/discussions/{discussion["number"]}'
        entry["_archived_comment_count"] = archived
        entry["_giscus_comment_count"] = giscus
        entry["_total_comment_count"] = archived + giscus


def load_extra_entries():
    if not EXTRA_ENTRIES.exists():
        return []
    entries = json.loads(EXTRA_ENTRIES.read_text(encoding="utf-8"))
    for i, entry in enumerate(entries):
        entry["_source"] = f"{EXTRA_ENTRIES} (entry {i + 1})"
        validate_post_header(entry.get("title_zh"), entry.get("date"), entry["_source"])
        if entry.get("modified"):
            validate_date(entry["modified"], entry["_source"], "modified")
        for lang in ("zh", "en"):
            key = f"content_{lang}_file"
            if key in entry:
                entry[f"content_{lang}"] = (ROOT / entry.pop(key)).read_text(encoding="utf-8")

    return entries


# ---------------------------------------------------------------------------
# Markdown posts: drop a .md into content/posts/ and a page is generated. The
# build reads content/posts/**.md (including the archive/ subfolder, where CI
# moves processed files), so an archived post keeps serving its page on every
# rebuild — the move is only for tidiness. example.md and *.en.md companions
# are skipped as standalone posts.
# ---------------------------------------------------------------------------
def load_markdown_entries():
    if not POSTS_DIR.exists():
        return []
    archive_plan(POSTS_DIR)
    entries = []
    for path in sorted(POSTS_DIR.rglob("*.md")):
        if not is_post(path):
            if path.name.endswith(".en.md") and path.parent != POSTS_DIR:
                primary = path.with_name(path.name[:-6] + ".md")
                if not primary.is_file():
                    raise ValueError(f"{path}: no matching primary manuscript {primary.name}")
            continue
        entry = markdown_file_to_entry(path)
        entries.append(entry)
        print(f"  markdown post: /{entry['url']}  <- {path.relative_to(ROOT)}")
    entries.sort(key=lambda e: e["date"], reverse=True)
    return entries


def validate_post_header(title, date, source):
    for field, value in (("title", title), ("date", date)):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{source}: missing or empty {field}")
    validate_date(date, source, "date")


def validate_date(value, source, field):
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}(?: \d{2}:\d{2}(?::\d{2})?)?", value):
        try:
            datetime.fromisoformat(value)
            return
        except ValueError:
            pass
    raise ValueError(f"{source}: invalid {field}; expected YYYY-MM-DD with optional HH:MM[:SS]")


def markdown_file_to_entry(path):
    meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
    title = meta.get("title") or meta.get("title_zh")
    validate_post_header(title, meta.get("date"), path)
    if "modified" in meta:
        validate_date(meta["modified"], path, "modified")
    slug = (meta.get("slug") or path.stem).strip()
    date = meta["date"].strip()
    if len(date) <= 10:
        date += " 00:00:00"
    year, month, day = date_only(date).split("-")[:3]
    kind = meta.get("type", "post")
    url = meta.get("url") or (f"{slug}/" if kind == "page" else f"{year}/{month}/{day}/{slug}/")
    if not url.endswith("/"):
        url += "/"
    content_zh = markdown_to_html(body)
    en_path = path.with_name(path.stem + ".en.md")
    if not en_path.exists() and path.parent.name == "archive":
        en_path = POSTS_DIR / f"{path.stem}.en.md"
    if en_path.exists():
        _, en_body = parse_frontmatter(en_path.read_text(encoding="utf-8"))
        content_en = markdown_to_html(en_body)
    else:
        en_body = body
        content_en = content_zh
    excerpt_zh = meta.get("excerpt") or meta.get("excerpt_zh") or short_text(content_zh, 140)
    excerpt_en = meta.get("excerpt_en") or (short_text(content_en, 140) if en_path.exists() else excerpt_zh)
    return {
        "id": 900000 + int(hashlib.md5(slug.encode("utf-8")).hexdigest()[:7], 16) % 99999,
        "_source": str(path),
        "type": kind,
        **({"page_group": meta["page_group"]} if "page_group" in meta else {}),
        "title_zh": title,
        "title_en": meta.get("title_en") or title,
        "excerpt_zh": excerpt_zh,
        "excerpt_en": excerpt_en,
        "content_zh": content_zh,
        "content_en": content_en,
        "_markdown": {"zh": body, "en": en_body},
        "date": date,
        "modified": meta.get("modified", date),
        "slug": slug,
        "url": url,
        "categories": resolve_md_terms(meta.get("categories", [])),
        "tags": resolve_md_terms(meta.get("tags", [])),
        "comments": [],
        "thumbnail": meta.get("thumbnail", ""),
        "pinned": meta.get("pinned", "false"),
        "pin_order": meta.get("pin_order", 0),
    }


def resolve_md_terms(tokens):
    """Keep explicit labels; the shared registry resolves bare slugs after all files load."""
    if isinstance(tokens, str):
        tokens = tokens.split(",")
    terms = []
    for token in tokens:
        token = str(token).strip()
        if not token:
            continue
        explicit_en = ""
        if "|" in token:
            parts = [part.strip() for part in token.split("|")]
            name = parts[0]
            slug = parts[1] if len(parts) > 1 and parts[1] else parts[0]
            explicit_en = parts[2] if len(parts) > 2 else ""
        else:
            slug = token
            name = slug
        term = {"name": name, "slug": slug}
        if explicit_en:
            term["name_en"] = explicit_en
        terms.append(term)
    return terms


def normalize_taxonomy(entries):
    # Categories and tags have independent URLs. A slug, not its spelling in a
    # particular article or language, identifies the term for every consumer.
    newest = sorted(entries, key=lambda e: (e.get("date", ""), e["url"]), reverse=True)
    for kind in ("categories", "tags"):
        registry = {}
        spellings = {}
        for entry in newest:
            for term in entry.get(kind, []):
                slug = term["slug"]
                other = spellings.setdefault(slug.casefold(), slug)
                if slug != other:
                    raise ValueError(f"{entry['url']}: conflicting {kind} slugs: {slug!r} and {other!r}; use one spelling")
                labels = registry.setdefault(slug, {"slug": slug})
                if term.get("name") and term["name"] != slug:
                    labels.setdefault("name", term["name"])
                if english := term.get("name_en") or term.get("label_en"):
                    labels.setdefault("name_en", english)
        for slug, labels in registry.items():
            labels.setdefault("name", slug)
            labels.setdefault("name_en", TERM_EN.get(slug) or auto_english_term_label(labels))
        for entry in entries:
            entry[kind] = [registry[slug] for slug in dict.fromkeys(t["slug"] for t in entry.get(kind, []))]


def parse_frontmatter(text):
    """Minimal YAML-ish frontmatter: `key: value` lines between leading --- fences.
    `[a, b, c]` and comma lists become lists; everything else is a string."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    match = re.match(r"^---[ \t]*\n(.*?)\n---[ \t]*\n?", text, re.S)
    if not match:
        return {}, text
    meta = {}
    for line in match.group(1).split("\n"):
        if not line.strip() or line.lstrip().startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key, value = key.strip(), value.strip()
        if value.startswith("#"):
            value = ""
        if value.startswith("[") and value.endswith("]"):
            value = [v.strip().strip("\"'") for v in value[1:-1].split(",") if v.strip()]
        else:
            value = value.strip("\"'")
        meta[key] = value
    return meta, text[match.end():]


# ---- Markdown -> HTML (stdlib only; covers the common blog subset) ----
def _md_escape(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def md_inline(text):
    # Protect math ($$..$$, $..$) and inline code from markdown processing so
    # emphasis/escaping can't mangle them; the math delimiters are left intact
    # for KaTeX to render client-side.
    keep = []

    def hold(fragment):
        keep.append(fragment)
        return f"\x00{len(keep) - 1}\x00"

    def protect(match):
        if match["code"] is not None:
            return hold("<code>" + _md_escape(match["code"]) + "</code>")
        return hold(_md_escape(match[0]))

    text = re.sub(r"(?P<fence>`+)(?P<code>.+?)(?P=fence)|\$\$.+?\$\$|(?<!\$)\$[^$\n]+?\$(?!\$)", protect, text)
    text = _md_escape(text)
    text = re.sub(
        r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"([^\"]*)\")?\)",
        lambda m: f'<img src="{m.group(2)}" alt="{m.group(1)}"' + (f' title="{m.group(3)}"' if m.group(3) else "") + ">",
        text,
    )
    text = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)(?:\s+\"([^\"]*)\")?\)",
        lambda m: f'<a href="{m.group(2)}"' + (f' title="{m.group(3)}"' if m.group(3) else "") + f">{m.group(1)}</a>",
        text,
    )
    text = re.sub(r"\*\*([^*]+)\*\*|__([^_]+)__", lambda m: f"<strong>{m.group(1) or m.group(2)}</strong>", text)
    text = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", text)
    text = re.sub(r"\*(?=\S)([^*\n]+?)(?<=\S)\*", r"<em>\1</em>", text)
    text = re.sub(r"(?<![A-Za-z0-9_])_(?=\S)([^_\n]+?)(?<=\S)_(?![A-Za-z0-9_])", r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)


def _md_list(lines, i, base_indent):
    items, ordered, n = [], None, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            nxt = i + 1
            if nxt < n and re.match(r"^\s*([-*+]|\d+\.)\s+", lines[nxt]) and (len(lines[nxt]) - len(lines[nxt].lstrip())) >= base_indent:
                i = nxt
                continue
            break
        indent = len(line) - len(line.lstrip())
        match = re.match(r"^([-*+]|\d+\.)\s+(.*)$", line.strip())
        if not match or indent < base_indent:
            break
        if indent > base_indent:
            i, sub = _md_list(lines, i, indent)
            if items:
                items[-1] = items[-1][:-len("</li>")] + sub + "</li>"
            continue
        this_ordered = bool(re.match(r"^\d+\.$", match.group(1)))
        if ordered is None:
            ordered = this_ordered
        elif this_ordered != ordered:
            break  # marker type changed at same indent -> a new list starts
        items.append(f"<li>{md_inline(match.group(2).strip())}</li>")
        i += 1
    tag = "ol" if ordered else "ul"
    return i, f"<{tag}>{''.join(items)}</{tag}>"


def _md_table(lines, i):
    header = [c.strip() for c in lines[i].strip().strip("|").split("|")]
    i += 2  # header row + the ---|--- separator
    rows, n = [], len(lines)
    while i < n and lines[i].strip() and "|" in lines[i]:
        rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
        i += 1
    head = "".join(f"<th>{md_inline(c)}</th>" for c in header)
    body = "".join("<tr>" + "".join(f"<td>{md_inline(c)}</td>" for c in row) + "</tr>" for row in rows)
    return i, f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def markdown_to_html(text):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out, para, i, n = [], [], 0, len(lines)

    def flush():
        if para:
            out.append("<p>" + md_inline(" ".join(para).strip()) + "</p>")
            para.clear()

    while i < n:
        line, stripped = lines[i], lines[i].strip()
        fence = re.match(r"^(```|~~~)(.*)$", stripped)
        if fence:
            flush()
            mark, hint, code, i = fence.group(1), fence.group(2).strip(), [], i + 1
            while i < n and lines[i].strip()[:3] != mark:
                code.append(lines[i])
                i += 1
            i += 1
            cls = f' class="language-{_md_escape(hint)}"' if hint else ""
            out.append(f"<pre><code{cls}>{_md_escape(chr(10).join(code))}</code></pre>")
            continue
        if not stripped:
            flush()
            i += 1
            continue
        heading = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if heading:
            flush()
            level = len(heading.group(1))
            out.append(f"<h{level}>{md_inline(heading.group(2).strip())}</h{level}>")
            i += 1
            continue
        if re.match(r"^([*\-_])(?:\s*\1){2,}\s*$", stripped):
            flush()
            out.append("<hr>")
            i += 1
            continue
        if stripped.startswith(">"):
            flush()
            quote = []
            while i < n and lines[i].strip().startswith(">"):
                quote.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append(f"<blockquote>{markdown_to_html(chr(10).join(quote))}</blockquote>")
            continue
        if "|" in line and i + 1 < n and re.match(r"^\s*\|?(\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$", lines[i + 1]):
            flush()
            i, table = _md_table(lines, i)
            out.append(table)
            continue
        if re.match(r"^\s*([-*+]|\d+\.)\s+", line):
            flush()
            i, lst = _md_list(lines, i, len(line) - len(line.lstrip()))
            out.append(lst)
            continue
        para.append(stripped)
        i += 1
    flush()
    return "\n".join(out)


def is_pinned(entry):
    value = entry.get("pinned", False)
    enabled = value.strip().lower() in {"true", "yes", "1"} if isinstance(value, str) else value is True
    return entry.get("type") == "post" and enabled


def post_pin_order(entry):
    try:
        return int(entry.get("pin_order", 0))
    except (TypeError, ValueError):
        return 0


def sort_post_stream(entries):
    # Keep dates untouched; stable sorting breaks equal pin priorities by date.
    dated = sorted(entries, key=lambda entry: (entry.get("date", ""), entry.get("url", "")), reverse=True)
    return sorted(dated, key=lambda entry: (not is_pinned(entry), post_pin_order(entry) if is_pinned(entry) else 0))


def build_summary(entries):
    posts = [entry for entry in entries if entry["type"] == "post"]
    pages = [entry for entry in entries if entry["type"] == "page"]
    return {
        "posts": len(posts),
        "pages": len(pages),
        "comments": sum(entry_comment_count(entry) for entry in entries),
        "categories": len({term["slug"] for entry in entries for term in entry.get("categories", [])}),
        "tags": len({term["slug"] for entry in entries for term in entry.get("tags", [])}),
    }


DATE_META_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><use href="#meta-date-icon"></use></svg>'
COMMENT_META_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><use href="#meta-comment-icon"></use></svg>'
META_ICON_SPRITE = """
  <svg class="icon-sprite" aria-hidden="true" focusable="false">
    <symbol id="meta-date-icon" viewBox="0 0 24 24">
      <rect x="4.5" y="5.5" width="15" height="15" rx="3"></rect>
      <path d="M8 3.5v4M16 3.5v4M5 10h14"></path>
    </symbol>
    <symbol id="meta-comment-icon" viewBox="0 0 24 24">
      <path d="M5 5.5h14a1.5 1.5 0 0 1 1.5 1.5v8.2a1.5 1.5 0 0 1-1.5 1.5H10l-5 4v-14A1.5 1.5 0 0 1 6.5 5.5z"></path>
    </symbol>
  </svg>
"""


def entry_comment_count(entry):
    if "_total_comment_count" in entry:
        return int(entry.get("_total_comment_count") or 0)
    return len(entry.get("comments", []))


def entry_meta_html(entry, lang, include_author=False):
    date = date_only(entry["date"])
    count = entry_comment_count(entry)
    parts = [
        f'<span class="meta-item meta-date">{DATE_META_ICON}<time datetime="{esc(date)}">{esc(date)}</time></span>',
        f'<span class="meta-item meta-comments">{COMMENT_META_ICON}<span>{count}</span><span>{esc(I18N[lang]["comments"])}</span></span>',
    ]
    if is_pinned(entry):
        parts.insert(0, f'<span class="pin-badge">{esc(I18N[lang]["pinned"])}</span>')
    if include_author:
        parts.insert(1, '<span class="meta-item meta-author"><span>Yi Xu</span></span>')
    return "".join(parts)


def auto_english_term_label(term):
    explicit = term.get("name_en") or term.get("label_en")
    if explicit:
        return explicit
    slug = term.get("slug", "")
    if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", slug):
        acronyms = {"ai", "api", "css", "gpt", "gui", "html", "ios", "llm", "mvc", "nlp", "sql", "svm"}
        words = []
        for part in slug.split("-"):
            words.append(part.upper() if part.lower() in acronyms else part.capitalize())
        return " ".join(words)
    return term.get("name", slug)


def ensure_dir(path):
    path.parent.mkdir(parents=True, exist_ok=True)


def write(path, text):
    ensure_dir(path)
    path.write_text(text, encoding="utf-8")


def date_only(value):
    return value.split(" ", 1)[0]


def rel_url(from_file, target):
    from_dir = Path(from_file).parent
    return Path(
        __import__("os").path.relpath(target, from_dir)
    ).as_posix()


def page_file(path):
    clean = path.strip("/")
    if not clean:
        return OUT / "index.html"
    return OUT / clean / "index.html"


def site_url_for_file(file):
    try:
        rel = Path(file).resolve().relative_to(OUT.resolve()).as_posix()
    except ValueError:
        rel = "index.html"
    if rel == "index.html":
        path = ""
    elif rel.endswith("/index.html"):
        path = rel[:-len("index.html")]
    else:
        path = rel
    return SITE_URL.rstrip("/") + "/" + path


def path_to_file(path):
    return page_file(path)


def entry_path(entry, lang):
    return f"{lang}/{entry['url']}"


def term_path(kind, slug, lang):
    return f"{lang}/{kind}/{slug}/"


def archive_path(lang, page=1):
    return f"{lang}/archive/" if page == 1 else f"{lang}/archive/page/{page}/"


def esc(value):
    return html.escape(str(value or ""), quote=True)


def asset_url(value):
    parsed = urlparse(value or "")
    path = parsed.path
    if parsed.netloc.lower() in SOURCE_HOSTS | {"120.26.77.114", ""} and path.startswith("/wp-content/uploads/"):
        path = path.removeprefix("/wp-content/uploads")
    elif parsed.netloc.lower() != "cdn.omegaxyz.com":
        return value or ""
    for suffix in (".png", "-300x150.png"):
        if unquote(path) == "/2017/08/混淆矩阵" + suffix:
            path = "/2017/08/confusion-matrix" + suffix
            break
    if parsed.netloc.lower() == "cdn.omegaxyz.com" and path == parsed.path:
        return value
    return CDN + path + ("?" + parsed.query if parsed.query else "") + ("#" + parsed.fragment if parsed.fragment else "")


def term_label(term, lang):
    if lang == "en":
        return term.get("name_en") or term.get("label_en") or TERM_EN.get(term["slug"], term["name"])
    return term["name"]


def term_info(term, count=0):
    info = {"name": term["name"], "slug": term["slug"], "count": count}
    for key in ("name_en", "label_en"):
        if term.get(key):
            info[key] = term[key]
    return info


def term_pill(term, lang, kind, href=""):
    label = term_label(term, lang)
    text = esc(label)
    cls = f"pill term-pill term-{kind}"
    if href:
        return f'<a class="{cls}" href="{href}"><span>{text}</span></a>'
    return f'<span class="{cls}"><span>{text}</span></span>'


def render_term_pills(entry, lang, current, limit_categories=3, limit_tags=5):
    pills = []
    for kind, key, limit in (("category", "categories", limit_categories), ("tag", "tags", limit_tags)):
        links = []
        for term in entry[key][:limit]:
            href = rel_url(current, path_to_file(term_path(kind, term["slug"], lang))) if current else ""
            links.append(term_pill(term, lang, kind, href))
        if links:
            pills.append(f'<div><dt>{esc(I18N[lang][key])}</dt><dd>{"".join(links)}</dd></div>')
    return f'<dl class="terms post-terms">{"".join(pills)}</dl>' if pills else ""


def normalize_legacy_path(value):
    parsed = urlparse(value)
    raw_path = parsed.path if parsed.scheme or parsed.netloc else value.split("?", 1)[0].split("#", 1)[0]
    path = unquote(raw_path).strip("/")
    if path and not path.endswith("/"):
        path += "/"
    return path


def build_legacy_map(site):
    legacy = {"": {"zh": "zh/", "en": "en/"}}
    for entry in site["entries"]:
        path = normalize_legacy_path(entry["url"])
        legacy[path] = {"zh": entry_path(entry, "zh"), "en": entry_path(entry, "en")}
        if not entry.get("_authored") and entry.get("id"):
            legacy[f"?p={entry['id']}"] = legacy[path]
    terms_by_kind = {"category": {}, "tag": {}}
    for entry in site["entries"]:
        for kind, key in (("category", "categories"), ("tag", "tags")):
            for term in entry[key]:
                terms_by_kind[kind][term["slug"]] = term
    for kind, collection in terms_by_kind.items():
        wp_kind = "category" if kind == "category" else "tag"
        for term in collection.values():
            path = normalize_legacy_path(f"{wp_kind}/{term['slug']}/")
            legacy[path] = {
                "zh": term_path(kind, term["slug"], "zh"),
                "en": term_path(kind, term["slug"], "en"),
            }
    return legacy


def internal_target(value, lang, legacy):
    if not value:
        return ""
    if value.startswith("//"):
        value = "https:" + value
    parsed = urlparse(value)
    if parsed.scheme and parsed.scheme not in ("https", "http"):
        return ""
    if parsed.netloc and parsed.netloc.lower() not in SOURCE_HOSTS:
        return ""
    if not parsed.netloc and not parsed.path.startswith("/"):
        return ""
    target_lang = "en" if parsed.netloc.lower() == "en.omegaxyz.com" else lang

    path = normalize_legacy_path(value)
    if path.startswith("wp-content/uploads/"):
        return CDN + "/" + parsed.path.lstrip("/").removeprefix("wp-content/uploads/")
    if path in legacy:
        return legacy[path][target_lang]
    return ""


def rewrite_url(value, lang, current_file, legacy):
    cleaned = value.strip().strip("“”‘’")
    if re.match(r"^[A-Za-z]:[\\/]", cleaned):
        return "#"
    if cleaned != value and urlparse(cleaned if not cleaned.startswith("//") else "https:" + cleaned).scheme in ("http", "https"):
        value = cleaned
    parsed = urlparse(value)
    media = asset_url(value)
    if media != value:
        return media
    if parsed.netloc.lower() in SOURCE_HOSTS or (not parsed.netloc and not parsed.scheme):
        retired = parsed.path.rstrip("/") + "/"
        if retired in RETIRED_LINKS:
            return rel_url(current_file, path_to_file(retired.strip("/")))
        if parsed.path in ("", "/", "/index.php") and parsed.query:
            pairs = parse_qsl(parsed.query, keep_blank_values=True)
            params = dict(pairs)
            source = next((k for k in ("p", "page_id") if k in params), None)
            lang_target = "en" if parsed.netloc.lower() == "en.omegaxyz.com" else lang
            item = legacy.get("?p=" + params.get(source, ""))
            if item or (not source and "s" in params):
                target = item[lang_target] if item else f"{lang_target}/search/"
                remaining = [(k if k != "s" else "q", v) for k, v in pairs if k != source]
                return (rel_url(current_file, path_to_file(target)) + ("?" + urlencode(remaining) if remaining else "")
                        + ("#" + parsed.fragment if parsed.fragment else ""))
            if source:
                return value
        if parsed.path.rstrip("/") in ("/feed", "/feed/rss2", "/comments/feed"):
            return "/comments/rss.xml" if parsed.path.startswith("/comments/") else f"/{lang}/rss.xml"
    target = internal_target(value, lang, legacy)
    if not target:
        return value
    parsed = urlparse(value)
    href = target if target.startswith("https://") else rel_url(current_file, path_to_file(target))
    return href + ("?" + parsed.query if parsed.query else "") + ("#" + parsed.fragment if parsed.fragment else "")


def rewrite_srcset(value, lang, current_file, legacy):
    pieces = []
    for candidate in value.split(","):
        bits = candidate.strip().split()
        if not bits:
            continue
        bits[0] = rewrite_url(bits[0], lang, current_file, legacy)
        pieces.append(" ".join(bits))
    return ", ".join(pieces)


def fix_post_footer(markup):
    """Wrap migrated WordPress post footers so translated license text keeps
    readable line breaks instead of collapsing into one long inline run."""
    m = re.search(r"(更多内容访问|For more, visit|More content access)", markup)
    if not m:
        return markup
    i = m.start()
    before = markup[:i]
    if re.search(r"<p\b[^>]*>\s*$", before, flags=re.I):
        return markup
    if len(markup) - i > 700:
        return markup  # already wrapped, or not the trailing footer
    head = re.sub(r"(?:\s|&nbsp;|\r|\n)+$", "", before)
    footer_text = markup[i:].strip()
    footer_text = re.sub(r"\[([^\]\n]+)\]\s+\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', footer_text)
    footer_text = re.sub(
        r"\s+(All website codes are authorized by|Original code on this site is licensed under)",
        r"\n\1",
        footer_text,
    )
    footer_text = re.sub(
        r"\s+(Website articles are authorized by|original articles are licensed under)",
        r"\n\1",
        footer_text,
    )
    footer_text = re.sub(r"\s+((?:Copyright\s*)?[©□]\s*\d{4}\b|\d{4}\s*•\s*OmegaXYZ\b)", r"\n\1", footer_text)
    lines = [ln.strip() for ln in re.split(r"\r?\n", footer_text) if ln.strip() and ln.strip() != "&nbsp;"]
    return head + '\n<p class="post-footer">' + "<br>".join(lines) + "</p>"


# Migrated reference lists are raw text lines ("[1] ...") separated by blank
# lines, so they collapse onto a single line in HTML. Give each one its own line.
REF_RUN_RE = re.compile(r"\[\d+\][^\r\n]*(?:\r?\n\r?\n\[\d+\][^\r\n]*)+")


def fix_reference_list(markup):
    def repl(match):
        lines = re.split(r"\r?\n\r?\n", match.group(0))
        return "<br>".join(line.strip() for line in lines)

    return REF_RUN_RE.sub(repl, markup)


# WordPress migration cruft: headings that are empty (whitespace/&nbsp;/<br>) or
# wrap nothing but an image, plus empty paragraphs that add stray vertical gaps.
# Drop the empty ones; unwrap image-only headings so the image survives without
# the bogus heading semantics.
EMPTY_HEADING_RE = re.compile(r"<h([1-6])\b[^>]*>(?:\s|&nbsp;|<br\s*/?>)*</h\1>", re.I)
IMG_ONLY_HEADING_RE = re.compile(
    r"<h([1-6])\b[^>]*>\s*((?:<a\b[^>]*>\s*)?<img\b[^>]*?>\s*(?:</a>\s*)?)</h\1>", re.I
)
EMPTY_PARA_RE = re.compile(r"<p\b[^>]*>(?:\s|&nbsp;|<br\s*/?>)*</p>", re.I)


def clean_block_cruft(markup):
    markup = IMG_ONLY_HEADING_RE.sub(lambda m: m.group(2).strip(), markup)
    markup = EMPTY_HEADING_RE.sub("", markup)
    markup = EMPTY_PARA_RE.sub("", markup)
    return markup


def img_attr(attrs, name):
    match = re.search(rf'\b{name}=(["\'])(.*?)\1', attrs, flags=re.I)
    return match.group(2) if match else ""


def append_img_class(attrs, class_name):
    if not class_name:
        return attrs
    match = re.search(r'\bclass=(["\'])(.*?)\1', attrs, flags=re.I)
    if match:
        classes = match.group(2).split()
        if class_name not in classes:
            classes.append(class_name)
        return attrs[:match.start(2)] + " ".join(classes) + attrs[match.end(2):]
    return attrs.rstrip() + f' class="{class_name}"'


def enhance_img_tag(match):
    attrs = match.group(1).rstrip().removesuffix("/").rstrip()
    # The WordPress QuickLaTeX cache was not migrated. Its alt carries the source.
    if "/wp-content/ql-cache/" in attrs:
        src = urlparse(img_attr(attrs, "src"))
        classes = img_attr(attrs, "class").split()
        formula = html.unescape(img_attr(attrs, "alt")).strip()
        if (formula and src.hostname in (None, "omegaxyz.com", "www.omegaxyz.com")
                and src.path.startswith("/wp-content/ql-cache/")):
            if "ql-img-inline-formula" in classes:
                return r"\(" + html.escape(formula, quote=False) + r"\)"
            if "ql-img-displayed-equation" in classes:
                return r"\[" + html.escape(formula, quote=False) + r"\]"
    if not re.search(r"\bloading=", attrs, flags=re.I):
        attrs += ' loading="lazy"'
    if not re.search(r"\bdecoding=", attrs, flags=re.I):
        attrs += ' decoding="async"'
    try:
        width = int(float(img_attr(attrs, "width")))
        height = int(float(img_attr(attrs, "height")))
    except ValueError:
        width = height = 0
    if width > 0 and height > 0:
        # Use declared dimensions before lazy images acquire intrinsic sizes.
        reservation = f"--image-width:{width}px;--image-ratio:{width}/{height};"
        style = re.search(r'\bstyle=(["\'])(.*?)\1', attrs, flags=re.I)
        if style:
            existing = style.group(2).rstrip().rstrip(";")
            attrs = attrs[:style.start(2)] + existing + ";" + reservation + attrs[style.end(2):]
        else:
            attrs += f' style="{reservation}"'
        ratio = width / height
        if ratio < 0.78:
            attrs = append_img_class(attrs, "image-portrait")
        elif ratio > 1.45:
            attrs = append_img_class(attrs, "image-wide")
        if width <= 420:
            attrs = append_img_class(attrs, "image-small")
    return f"<img{attrs}>"


def dedupe_html_ids(markup):
    seen = defaultdict(int)

    def repl(match):
        quote_char = match.group(1)
        value = match.group(2)
        if not value:
            return match.group(0)
        seen[value] += 1
        if seen[value] == 1:
            return match.group(0)
        next_value = f"{value}-{seen[value]}"
        return f'id={quote_char}{html.escape(next_value, quote=True)}{quote_char}'

    return re.sub(r'\bid=(["\'])(.*?)\1', repl, markup, flags=re.I)


class ArticleLinks(HTMLParser):
    """Normalize link targets without reserializing the surrounding article."""

    def apply(self, markup):
        if "<a" not in markup.lower():
            return markup
        self.line_starts = [0] + [m.end() for m in re.finditer(r"\n", markup)]
        self.edits = []
        self.feed(markup)
        self.close()
        parts, cursor = [], 0
        for start, end, tag in self.edits:
            parts.extend((markup[cursor:start], tag))
            cursor = end
        parts.append(markup[cursor:])
        return "".join(parts)

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        values = dict(attrs)
        if values.get("href") is None:
            return
        try:
            url = urlparse(values["href"].strip())
            host = url.hostname
        except ValueError:
            return
        if url.scheme not in ("", "http", "https") or (url.scheme and not host):
            return
        if not host or host in SOURCE_HOSTS:
            if (values.get("target") or "").lower() != "_blank":
                return
            attrs = [(k, v) for k, v in attrs if k != "target"]
        else:
            rel = (values.get("rel") or "").lower().split()
            if values.get("target") == "_blank" and {"noopener", "noreferrer"} <= set(rel) and "opener" not in rel:
                return
            tokens = dict.fromkeys([t for t in rel if t != "opener"] + ["noopener", "noreferrer"])
            attrs = [(k, v) for k, v in attrs if k not in ("target", "rel")]
            attrs.extend((("target", "_blank"), ("rel", " ".join(tokens))))
        text = "".join(" " + k + (f'="{esc(v)}"' if v is not None else "") for k, v in attrs)
        raw = self.get_starttag_text()
        line, col = self.getpos()
        start = self.line_starts[line - 1] + col
        self.edits.append((start, start + len(raw), "<a" + text + ("/>" if raw.endswith("/>") else ">")))


def rewrite_content(markup, lang, current_file, legacy):
    markup = markup or ""
    markup = re.sub(r"\[latexpage\]\s*", "", markup, flags=re.I)
    markup = re.sub(
        r"\[([^\]\n]+)\]\((https?://[^)\s]+)\)",
        r'<a href="\2">\1</a>',
        markup,
    )
    markup = fix_post_footer(markup)
    markup = fix_reference_list(markup)
    markup = clean_block_cruft(markup)

    def repl(match):
        attr, quote_char, value = match.groups()
        if attr.lower() == "srcset":
            rewritten = rewrite_srcset(value, lang, current_file, legacy)
        else:
            parsed = urlparse(value)
            if attr.lower() == "href" or (parsed.query and ((not parsed.netloc and not parsed.scheme) or parsed.netloc.lower() in SOURCE_HOSTS)):
                value = html.unescape(value)
            rewritten = rewrite_url(value, lang, current_file, legacy)
        return f'{attr}={quote_char}{html.escape(rewritten, quote=True)}{quote_char}'

    rewritten = re.sub(r'\b(href|src|srcset)=(["\'])(.*?)\2', repl, markup, flags=re.I)
    rewritten = re.sub(r"<img\b([^>]*)>", enhance_img_tag, rewritten, flags=re.I)
    rewritten = dedupe_html_ids(rewritten)
    return ArticleLinks().apply(rewritten)


def strip_tags(markup):
    text = re.sub(r"<(script|style|pre|code)[^>]*>.*?</\1>", " ", markup or "", flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return html.unescape(re.sub(r"\s+", " ", text)).strip()


def first_image(entry):
    if entry.get("thumbnail"):
        return asset_url(entry["thumbnail"])
    match = re.search(r'<img[^>]+src=(["\'])(.*?)\1', entry.get("content_zh", ""), flags=re.I)
    return asset_url(match.group(2)) if match else ""


def short_text(value, length=92):
    text = re.sub(r"\s+", " ", strip_tags(value)).strip()
    if len(text) <= length:
        return text
    return text[:length].rstrip() + "..."


def _nav_icon(inner):
    return ('<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
            'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + inner + "</svg>")


NAV_ICONS = {
    "home": _nav_icon('<path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v9.5h13V10"/>'),
    "archive": _nav_icon('<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h10"/>'),
    "pages": _nav_icon('<path d="M8 3h6l4 4v14H8z"/><path d="M14 3v4h4"/>'),
    "categories": _nav_icon('<path d="M3 7a1 1 0 0 1 1-1h4.5l2 2H20a1 1 0 0 1 1 1v8a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/>'),
    "about": _nav_icon('<circle cx="12" cy="8" r="3.2"/><path d="M5.5 19.5c1.2-3.3 3.8-4.8 6.5-4.8s5.3 1.5 6.5 4.8"/>'),
    "lang": _nav_icon('<text x="3.4" y="15.7" font-size="9.8" font-family="system-ui, sans-serif" fill="currentColor" stroke="none" font-weight="760">中</text><path d="M13 16.6 16.7 7.1l3.7 9.5M14 13.7h5.4"/>'),
    "comment": _nav_icon('<path d="M4 5h16a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H9l-4 4V6a1 1 0 0 1 1-1z"/>'),
}


def nav(current_file, lang, title, alt_path):
    t = I18N[lang]
    other = "en" if lang == "zh" else "zh"
    # One list of destinations for the desktop bar and the narrow-screen disclosure.
    links = [
        (t["home"], f"{lang}/", NAV_ICONS["home"]),
        (t["archive"], archive_path(lang), NAV_ICONS["archive"]),
        (t["pages"], f"{lang}/pages/", NAV_ICONS["pages"]),
        (t["categories"], f"{lang}/categories/", NAV_ICONS["categories"]),
        (t["about"], "https://cv.omegaxyz.com/", NAV_ICONS["about"]),
    ]
    links.insert(4, (t["message"], f"{lang}/comment/", NAV_ICONS["comment"]))

    def nav_link(label, path, icon, compact=False):
        external = path.startswith("https://")
        href = esc(path) if external else rel_url(current_file, path_to_file(path))
        target = ' target="_blank" rel="noopener noreferrer"' if external else ""
        current = ' aria-current="page"' if not external and current_file == path_to_file(path) else ""
        cls = "browse-link" if compact else "nav-item nav-hide-m"
        return f'<a class="{cls}" href="{href}"{target}{current} title="{esc(label)}">{icon}<span class="nav-label">{esc(label)}</span></a>'

    link_html = "".join(nav_link(*item) for item in links)
    works = ("iOS 应用展墙" if lang == "zh" else "iOS App Gallery", f"{lang}/apps/",
             _nav_icon('<rect x="3" y="4" width="13" height="13" rx="2"/><path d="M8 20h11a2 2 0 0 0 2-2V8"/>'))
    menu_html = "".join(nav_link(*item, compact=True) for item in [*links[:4], works, *links[4:]])
    browse_label = "浏览" if lang == "zh" else "Browse"
    alt = rel_url(current_file, path_to_file(alt_path)) if alt_path else rel_url(current_file, path_to_file(f"{other}/"))
    theme_title = "跟随系统" if lang == "zh" else "System theme"
    theme_icon = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="5" width="16" height="11" rx="2"></rect><path d="M9 20h6M12 16v4"></path></svg>'
    return f"""
    <header class="site-header">
      <nav class="nav">
        <a class="brand" href="{rel_url(current_file, path_to_file(f'{lang}/'))}">
          <img src="{NAV_LOGO_URL}" alt="" width="32" height="32">
          <span class="brand-text"><strong>OmegaXYZ</strong></span>
        </a>
        <div class="nav-links">
          {link_html}
          <details class="nav-browse">
            <summary class="icon-button" aria-label="{browse_label}" title="{browse_label}">{NAV_ICONS["archive"]}</summary>
            <div class="browse-panel">{menu_html}</div>
          </details>
          <a class="nav-item nav-lang" href="{alt}" title="{esc(t['language'])}">{NAV_ICONS["lang"]}<span class="nav-label">{esc(t['language'])}</span></a>
          <a class="icon-button nav-github nav-hide-m" href="{esc(GITHUB_URL)}" target="_blank" rel="noopener noreferrer" aria-label="GitHub">{GITHUB_ICON}</a>
          <button class="icon-button" type="button" data-theme-toggle aria-label="{esc(theme_title)}" title="{esc(theme_title)}">{theme_icon}</button>
        </div>
      </nav>
    </header>
    """


def site_runtime_days():
    start = datetime.strptime(SITE_START_DATE, "%Y-%m-%d").date()
    today = datetime.now(SITE_TIMEZONE).date()
    return max(0, (today - start).days)


def footer(current_file, lang):
    t = I18N[lang]
    friend_links = "".join(
        f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>'
        for label, url in FOOTER_LINKS
    )
    more = rel_url(current_file, path_to_file(f"{lang}/friends/"))
    privacy = rel_url(current_file, path_to_file(f"{lang}/privacy/"))
    sitemap = rel_url(current_file, OUT / "sitemap.xml")
    runtime_days = site_runtime_days()
    runtime = esc(t["footer_runtime"]).format(
        start=f'<time datetime="{SITE_START_DATE}">2017.4.18</time>',
        days=f'<span data-site-uptime data-site-start="{SITE_START_DATE}">{runtime_days}</span>'
    )
    return f"""
  <footer class="site-footer">
    <div class="wrap footer-grid">
      <section class="footer-brand">
        <a class="footer-logo" href="{rel_url(current_file, path_to_file(f'{lang}/'))}">
          <img src="{FAVICON_URL}" alt="" width="38" height="38">
          <span>OmegaXYZ</span>
        </a>
        <div class="footer-decl">
          <p class="footer-rights"><span>{esc(t["footer_copyright"])}</span>
            <span class="license-name">{esc(t["code_license"])}</span> <span class="license-name">{esc(t["article_license"])}</span></p>
          <p class="footer-registration"><a href="http://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer">{esc(t["footer_icp"])}</a> <span>{runtime}</span></p>
          <p><span>{esc(t["footer_business"])}: <a href="mailto:noverfitting@gmail.com">noverfitting@gmail.com</a></span>
            <a href="{privacy}">{esc(t["privacy"])}</a>
            <span class="footer-site-links"><a href="{sitemap}">{esc(t["sitemap"])}</a> <span aria-hidden="true" class="footer-sep">·</span> <a href="/{lang}/rss.xml">RSS</a> · <a href="/{lang}/atom.xml">Atom</a></span></p>
        </div>
      </section>
      <nav class="footer-friends" aria-label="{'友情链接' if lang == 'zh' else 'Friend links'}">
        {friend_links}
        <a class="more-link" href="{more}">{esc(t["footer_more_friends"])}</a>
      </nav>
    </div>
  </footer>
    """


def analytics_scripts():
    return """
  <script>
    var _hmt = _hmt || [];
    (function() {
      var hm = document.createElement("script");
      hm.src = "https://hm.baidu.com/hm.js?1ff2438a5cf31d5625e00ac67e811160";
      var s = document.getElementsByTagName("script")[0];
      s.parentNode.insertBefore(hm, s);
    })();
  </script>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-B96MD38Q4R"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag("js", new Date());
    gtag("config", "G-B96MD38Q4R");
  </script>
    """


THEME_SCRIPT = (
    '<script>(function(){try{var t=localStorage.getItem("theme");'
    'if(t!=="light"&&t!=="dark"&&t!=="system")t="system";'
    'var dark=t==="dark"||(t==="system"&&matchMedia("(prefers-color-scheme: dark)").matches);'
    'document.documentElement.dataset.theme=dark?"dark":"light";'
    'document.documentElement.dataset.themeMode=t;}catch(e){}})();</script>'
)
ADSENSE_SCRIPT = (
    '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?'
    'client=ca-pub-1034651202564955" crossorigin="anonymous"></script>'
)
MATH_ASSETS = """
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.22/dist/katex.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.22/dist/contrib/auto-render.min.js"></script>"""
CODE_ASSETS = """
  <script defer src="https://cdn.jsdelivr.net/gh/highlightjs/cdn-release@11.9.0/build/highlight.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/gh/highlightjs/cdn-release@11.9.0/build/languages/matlab.min.js"></script>"""


def needs_math(body):
    # Use the same opening delimiters and ignored elements as KaTeX auto-render.
    text = re.sub(r"<(pre|code|script|style|textarea)\b[^>]*>.*?</\1>", "", body, flags=re.I | re.S)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return r"\(" in text or r"\[" in text or text.count("$") >= 2


def reader_tools(lang):
    view, copy = ("打开 Markdown", "复制 Markdown") if lang == "zh" else ("Open Markdown", "Copy Markdown")
    icon = _nav_icon('<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>')
    return (f'<div class="md-tools"><a type="text/markdown" href="index.md">{NAV_ICONS["pages"]}{view}</a>'
            f'<button type="button" data-md-copy hidden aria-label="{copy}" title="{copy}">{icon}<span>{copy}</span></button>'
            '<span role="status"></span></div>')


def layout(current_file, lang, title, body, description="", alt_path="", article_assets=False, image="", feature="", markdown_kind="", article_images=False):
    css = rel_url(current_file, OUT / "assets/site.css") + f"?v={ASSET_VERSION}"
    js = rel_url(current_file, OUT / "assets/site.js") + f"?v={ASSET_VERSION}"
    katex = "https://cdn.jsdelivr.net/npm/katex@0.16.22/dist/katex.min.css"
    desc = description or I18N[lang]["intro"]
    canonical = site_url_for_file(current_file)
    revision = os.getenv("GITHUB_SHA", "")
    release_meta = f'<meta name="site-revision" content="{revision}">' if re.fullmatch("[a-f0-9]{40}", revision) else ""
    other = "en" if lang == "zh" else "zh"
    alternate = site_url_for_file(path_to_file(alt_path)) if alt_path else site_url_for_file(path_to_file(f"{other}/"))
    og_image = image or LOGO_URL
    page_title = f"{title} · OmegaXYZ"
    if current_file == path_to_file(f"{lang}/"):
        page_title = ("OmegaXYZ · 徐奕的技术与研究笔记" if lang == "zh"
                      else "OmegaXYZ · Research & Engineering Notes")
    math_assets = article_assets and needs_math(body)
    head_katex = (
        '\n  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>'
        f'\n  <link rel="stylesheet" href="{katex}">'
    ) if math_assets else ""
    body_assets = MATH_ASSETS if math_assets else ""
    if article_assets and re.search(r"<pre\b", body, re.I):
        body_assets += CODE_ASSETS
    version = {"article-graph": "20261127-graph-day1", "article-contents": "20261202-single-outline"}.get(feature, ASSET_VERSION)
    feature_css = f'<link rel="stylesheet" href="/assets/{feature}.css?v={version}">' if feature else ""
    feature_js = f'<script type="module" src="/assets/{feature}.js?v={version}"></script>' if feature else ""
    if article_images or feature == "app-gallery":
        feature_css += f'<link rel="stylesheet" href="/assets/image-viewer.css?v={ASSET_VERSION}">'
    if article_images:
        feature_js += f'<script type="module" src="/assets/article-images.js?v={ASSET_VERSION}"></script>'
    reader_head = '<link rel="alternate" type="text/markdown" href="index.md">' if markdown_kind else ""
    reader_js = ""
    if markdown_kind == "post":
        reader_head += f'<link rel="stylesheet" href="/assets/markdown-tools.css?v={ASSET_VERSION}">'
        reader_js = '<script defer src="/assets/markdown-tools.js?v=1"></script>'
    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">{release_meta}
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="preconnect" href="https://cdn.omegaxyz.com">
  <link rel="preconnect" href="https://cv.omegaxyz.com">
  {THEME_SCRIPT}
  {ADSENSE_SCRIPT}
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="theme-color" content="#008d98">
  <link rel="canonical" href="{esc(canonical)}">
  <link rel="alternate" hreflang="{other}" href="{esc(alternate)}">
  <link rel="alternate" hreflang="{lang}" href="{esc(canonical)}">
  <link rel="alternate" type="application/rss+xml" title="OmegaXYZ RSS ({lang})" href="/{lang}/rss.xml">
  <link rel="alternate" type="application/atom+xml" title="OmegaXYZ Atom ({lang})" href="/{lang}/atom.xml">
  {reader_head}
  <meta property="og:site_name" content="OmegaXYZ">
  <meta property="og:type" content="{'article' if article_assets else 'website'}">
  <meta property="og:title" content="{esc(page_title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{esc(canonical)}">
  <meta property="og:image" content="{esc(og_image)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(page_title)}">
  <meta name="twitter:description" content="{esc(desc)}">
  <meta name="twitter:image" content="{esc(og_image)}">
  <link rel="icon" href="{FAVICON_URL}" type="image/png">
  <link rel="apple-touch-icon" href="{FAVICON_URL}">{head_katex}
  <link rel="stylesheet" href="{css}">{feature_css}
</head>
<body>
  {META_ICON_SPRITE}
  <a class="skip-link" href="#main-content">{esc(I18N[lang]["skip"])}</a>
  {nav(current_file, lang, title, alt_path)}
  <a id="main-content" tabindex="-1"></a>
  {body}
  {footer(current_file, lang)}
  <script src="{js}"></script>{body_assets}{feature_js}{reader_js}
  {analytics_scripts()}
</body>
</html>
"""


def article_graph_data(site):
    if "_graph" not in site:
        site["_graph"] = build_graph(site["entries"])
    return site["_graph"]


def home_graph_print(nodes):
    # A bounded two-hop sample around the newest connected article. No client graph runtime.
    root = next((i for i, node in enumerate(nodes) if node["near"]), None)
    if root is None:
        return ""
    direct = nodes[root]["near"]
    points = {root: (0, 0)}

    def place(index, angle, radius):
        points[index] = (round(radius * math.cos(angle), 1), round(radius * math.sin(angle), 1))

    for i, index in enumerate(direct):
        place(index, math.tau * i / len(direct) - 1.2, 39 + i % 2 * 9)
    for i, index in enumerate(direct):
        outer = [n for n in nodes[index]["near"] if n not in points][:3]
        for j, n in enumerate(outer):
            place(n, math.tau * i / len(direct) - 1.2 + (j - (len(outer) - 1) / 2) * .37, 73 + j % 2 * 9)
    edges = sorted({tuple(sorted((a, b))) for a in points for b in nodes[a]["near"] if b in points})
    lines = []
    for a, b in edges:
        (x, y), (u, v) = points[a], points[b]
        lines.append(f'M{x} {y}L{u} {v}')
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{3.8 if n == root else 2.4 if n in direct else 1.6}"/>'
                   for n, (x, y) in points.items())
    return (f'<svg class="directory-constellation" viewBox="-97 -90 194 180" aria-hidden="true" focusable="false">'
            '<g class="map-guides"><circle r="42"/><circle r="78"/><path d="M-91 0H91M0 -87V87"/></g>'
            f'<path class="map-threads" d="{"".join(lines)}"/><g class="map-nodes">{dots}</g></svg>')


def directory_link(site, route, href, title, caption, *, meta="", external=False, full=False):
    posts, _, nodes = article_graph_data(site)
    art = home_graph_print(nodes) if route == "article-graph" else directory_art(route, posts, TIMELINE)
    attrs = ' target="_blank" rel="noopener noreferrer"' if external else ''
    return (f'<a class="page-link{" page-card" if full else ""}" data-plate="{esc(route)}" href="{esc(href)}"{attrs}>'
            f'<span class="directory-art" aria-hidden="true">{art}</span>{meta}'
            f'<strong>{esc(title)}</strong><small>{esc(caption)}</small>'
            f'<span class="page-link-go" aria-hidden="true">{"↗" if external else "→"}</span></a>')


def render_home_directory(site, lang, current, by_route):
    zh = lang == "zh"
    short_titles = {"privacy": "本站隐私政策" if zh else "Site Privacy", "makefriends": "友链申请" if zh else "Link Exchange"}
    posts, _, _ = article_graph_data(site)
    def amount(n, unit, one, many):
        return f"{n} {unit}" if zh else f"{n} {one if n == 1 else many}"

    dated = sorted({p["date"][:4] for p in posts})
    captions = {
        "article-graph": amount(len(posts), "篇文章", "post", "posts"),
        "archive": " – ".join(dict.fromkeys((dated[0], dated[-1]))) if dated else "",
        "webhistory": amount(len(TIMELINE), "条大事记", "milestone", "milestones"),
        "apps": "iPad 与 iPhone" if zh else "iPad & iPhone",
        "about": "徐奕 · Yi Xu" if zh else "Yi Xu · CV",
        "privacy": "数据与 Cookie" if zh else "Data & cookies",
        "comment": amount(entry_comment_count(by_route.get("comment", {})), "条留言", "message", "messages"),
        "friends": amount(sum(bool(url) for _, _, url, _ in FRIEND_LINKS), "个站点", "site", "sites"),
        "makefriends": "交换站点链接" if zh else "Submit your site",
    }
    groups = []
    for group_zh, group_en, routes in HOME_PAGE_ROUTES:
        items = []
        for route in routes:
            if route == "about":
                href, title = ABOUT_URL, "关于我" if zh else "About Me"
            elif route in by_route:
                page = by_route[route]
                title = short_titles.get(route, page[f"title_{lang}"])
                href = rel_url(current, path_to_file(entry_path(page, lang)))
            else:
                continue
            items.append(directory_link(site, route, href, title, captions.get(route, ""), external=route == "about"))
        if items:
            groups.append(f'<section class="home-directory-group"><h3>{esc(group_zh if zh else group_en)}</h3>'
                          f'<ul>{"".join("<li>" + link + "</li>" for link in items)}</ul></section>')
    return (f'<section class="band home-directory" aria-labelledby="home-pages"><div class="section-head">'
            f'<h2 id="home-pages">{esc(I18N[lang]["pages"])}</h2><a class="directory-all" href="/{lang}/pages/">'
            f'{esc(I18N[lang]["all_pages"])} <span aria-hidden="true">→</span></a></div>'
            f'<div class="page-strip">{"".join(groups)}</div></section>')


def render_page_card(site, entry, lang, current_file):
    href = rel_url(current_file, path_to_file(entry_path(entry, lang)))
    summaries = {
        "comment": {"zh": "给徐奕留言，或读读以前访客留下的话。", "en": "Leave Yi Xu a note, or read messages from earlier visitors."},
        "makefriends": {"zh": "推荐你的网站，申请交换友情链接。", "en": "Introduce your website and request a link exchange."},
        "friends": {"zh": "独立博客与技术社区的友链目录。", "en": "Independent blogs and technical communities in the OmegaXYZ directory."},
        "webhistory": {"zh": "从建站至今的重要更新与迁移记录。", "en": "A timeline of changes, milestones and migrations at OmegaXYZ."},
        "archive": {"zh": "按关键词、分类或标签浏览历史文章。", "en": "Explore articles by keyword, category or tag."},
        "menu-bar-privacy": {"zh": "Menu Bar 如何在设备上处理系统状态与剪贴板信息。", "en": "How Menu Bar handles system readouts and clipboard information on your device."},
        "idevtools-privacy": {"zh": "iDevTools 在 Safari 中能访问哪些调试数据，以及如何处理这些数据。", "en": "What iDevTools can access while inspecting a Safari page, and how it handles that data."},
        "privacy": {"zh": "本站如何处理评论、Cookie 及访问数据。", "en": "How this site handles comments, cookies and visitor data."},
        "evolutionary-algorithm-navigator": {"zh": "从基础术语到算法实现，按主题查阅进化计算资料。", "en": "A subject guide to evolutionary computation, from terminology to implementations."},
        "python_navigator": {"zh": "按主题查阅 Python 笔记、代码示例与常见问题。", "en": "Python notes, code examples and common questions, organized by topic."},
    }
    route = entry["url"].strip("/")
    summary = summaries.get(route)
    excerpt = entry.get(f"excerpt_{lang}", "")
    if summary:
        excerpt = summary[lang]
    elif not excerpt:
        excerpt = short_text(entry.get(f"content_{lang}", ""), 132)
    date = esc(date_only(entry["date"]))
    return directory_link(site, route, href, entry[f"title_{lang}"], excerpt,
                          meta=f'<time class="page-card-date" datetime="{date}">{date}</time>', full=True)


def render_latest_row(entry, lang, current_file, eager=False):
    href = rel_url(current_file, path_to_file(entry_path(entry, lang)))
    image = first_image(entry)
    if image:
        loading = "eager" if eager else "lazy"
        priority = ' fetchpriority="high"' if eager else ""
        image_html = f'<span>OmegaXYZ</span><img src="{esc(image)}" alt="" loading="{loading}" decoding="async"{priority} width="200" height="132" onerror="this.remove()">'
    else:
        image_html = '<span>OmegaXYZ</span>'
    pills = render_term_pills(entry, lang, current_file, 2, 2)
    return f"""
    <article class="latest-row">
      <a class="latest-media" href="{href}">{image_html}</a>
      <div class="latest-copy">
        <h3><a href="{href}">{esc(entry[f'title_{lang}'])}</a></h3>
        <div class="meta meta-row">{entry_meta_html(entry, lang)}</div>
        <p>{esc(short_text(entry[f'excerpt_{lang}'], 160))}</p>
        {pills}
      </div>
    </article>
    """


# Orthographic outline at the tesseract's resting angle; the inner W cell is half its size.
TESSERACT_OUTLINE = "M-22.1 50.3L164.1 82.7M-22.1 50.3L-38.9 -158.9M-22.1 50.3L-147.3 126.5M164.1 82.7L147.3 -126.5M164.1 82.7L38.9 158.9M-38.9 -158.9L147.3 -126.5M-38.9 -158.9L-164.1 -82.7M147.3 -126.5L22.1 -50.3M-147.3 126.5L38.9 158.9M-147.3 126.5L-164.1 -82.7M38.9 158.9L22.1 -50.3M-164.1 -82.7L22.1 -50.3"


def render_home(site, lang, current=None):
    current = current or path_to_file(f"{lang}/")
    posts = sort_post_stream(e for e in site["entries"] if e["type"] == "post")
    pages = [e for e in site["entries"] if e["type"] == "page"]
    stats = site["summary"]
    all_rows = [render_latest_row(e, lang, current) for e in posts]
    home_data_file = current.parent / "home-rows.json"
    write(home_data_file, json.dumps(all_rows, ensure_ascii=False))
    home_data_url = rel_url(current, home_data_file)
    latest_rows = "".join(render_latest_row(e, lang, current, eager=i == 0) for i, e in enumerate(posts[:9]))
    by_route = {p["url"].strip("/"): p for p in pages}
    term_counts = {}
    for entry in posts:
        for term in entry["categories"]:
            term_counts.setdefault(term["slug"], term_info(term))
            term_counts[term["slug"]]["count"] += 1
    topic_pool = sorted(term_counts.values(), key=lambda item: (-item["count"], item["slug"]))
    topic_links = "".join(
        f'<a class="topic-chip" data-topic-item href="{rel_url(current, path_to_file(term_path("category", term["slug"], lang)))}">'
        f'<span>{esc(term_label(term, lang))}</span><strong>{term.get("count", 0)}</strong></a>'
        for term in topic_pool
    )
    t = I18N[lang]
    search_index = rel_url(current, OUT / f"{lang}/search-index.json")
    stat_archive = rel_url(current, path_to_file(archive_path(lang)))
    stat_pages = rel_url(current, path_to_file(f"{lang}/pages/"))
    stat_tags = rel_url(current, path_to_file(f"{lang}/categories/")) + "#tags"
    stat_comment = rel_url(current, path_to_file(f"{lang}/comment/"))
    stat_third = f'<li><a href="{stat_comment}"><strong>{stats["comments"]}</strong><span>{"全站评论" if lang == "zh" else "Comments"}</span></a></li>'
    body = f"""
    <main class="wrap home-edition">
      <div class="omega-stage" data-scene="omega" data-peaks="{','.join(str(t['count']) for t in sorted(term_counts.values(), key=lambda t: -t['count']))}" aria-hidden="true"></div>
      <section class="omega-hero">
        <div class="model-orbit" data-orbit tabindex="0" role="group" aria-label="{'四维超立方体：拖动或使用方向键旋转' if lang == 'zh' else 'Tesseract: drag or use the arrow keys to rotate'}"></div>
        <button class="scene-motion" data-motion type="button" aria-label="{'暂停背景动画' if lang == 'zh' else 'Pause background animation'}" data-resume="{'播放背景动画' if lang == 'zh' else 'Play background animation'}">
          <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path class="pause-mark" d="M8 5h2v14H8zM14 5h2v14h-2z"/><path class="play-mark" d="m7 4 13 8-13 8z"/></svg>
        </button>
        <svg class="facet-fallback" aria-hidden="true" focusable="false" viewBox="-190 -190 380 380" fill="none" stroke-linejoin="round" stroke-linecap="round">
          <defs><linearGradient id="facet-reflection" x2=".75" y2="1" gradientUnits="objectBoundingBox">
            <stop stop-color="var(--outer)" stop-opacity=".32"/><stop offset=".43" stop-color="var(--bridge)" stop-opacity=".08"/>
            <stop offset=".49" stop-color="var(--outer)" stop-opacity=".38"/><stop offset=".57" stop-color="var(--bridge)" stop-opacity=".08"/>
            <stop offset="1" stop-color="var(--inner)" stop-opacity=".24"/></linearGradient></defs>
          <path fill="url(#facet-reflection)" d="M-38.9 -158.9L147.3 -126.5L164.1 82.7L-22.1 50.3ZM-22.1 50.3L164.1 82.7L38.9 158.9L-147.3 126.5Z"/>
          <path class="dimension-edges" d="M-22.1 50.3L-11.1 25.1M164.1 82.7L82 41.3M-38.9 -158.9L-19.5 -79.5M147.3 -126.5L73.6 -63.3M-147.3 126.5L-73.6 63.3M38.9 158.9L19.5 79.5M-164.1 -82.7L-82 -41.3M22.1 -50.3L11.1 -25.1"/>
          <path class="outer-cell" d="{TESSERACT_OUTLINE}"/>
          <path class="inner-cell" transform="scale(.5)" d="{TESSERACT_OUTLINE}"/>
        </svg>
        <div class="omega-copy">
          <h1 class="site-name-only">OmegaXYZ</h1>
          <button type="button" class="word-cycle" data-word-cycle aria-label="{'切换随机单词' if lang == 'zh' else 'Show another word'}"><span lang="en" data-word>Pondering</span><span class="word-dots" aria-hidden="true">…</span></button>
          <form class="search-box home-search" role="search" action="/{lang}/search/" method="get" data-search="{search_index}">
            {product_shortcuts(site, lang)}
            <svg class="search-glyph" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="10.8" cy="10.8" r="7.2"/><path d="m16 16 5 5"/></svg>
            <input type="search" name="q" enterkeyhint="search" placeholder="{esc(t['search_placeholder'])}" aria-label="{esc(t['search'])}">
            <div class="search-results" data-search-results></div>
          </form>
        </div>
      </section>
      <ul class="stats-row" aria-label="Site statistics">
        <li><a href="{stat_archive}"><strong>{stats['posts']}</strong><span>{"文章" if lang == "zh" else "Posts"}</span></a></li>
        <li><a href="{stat_pages}"><strong>{stats['pages']}</strong><span>{esc(t['pages'])}</span></a></li>
        {stat_third}
        <li><a href="{stat_tags}"><strong>{stats['tags']}</strong><span>{esc(t['tags'])}</span></a></li>
      </ul>
      <section class="home-panel" data-home-topics>
        <div class="topic-bar">
          <div class="topic-rail" data-topic-rail aria-label="{esc(t['categories'])}">
            {topic_links}
          </div>
          <button class="topic-refresh" type="button" data-topic-refresh aria-label="{esc(t['shuffle_topics'])}" title="{esc(t['shuffle_topics'])}">↻</button>
        </div>
      </section>
      <section class="band" data-home-latest data-home-data="{home_data_url}">
        <div class="section-head">
          <h2>{esc(t['latest'])}</h2>
          <div class="home-tabs" role="group" aria-label="{esc(t['latest'])}">
            <button class="home-tab is-active" type="button" data-home-mode="latest" aria-pressed="true">{esc(t['tab_latest'])}</button>
            <button class="home-tab" type="button" data-home-mode="random" aria-pressed="false">{esc(t['tab_random'])}</button>
          </div>
        </div>
        <div class="latest-list" data-home-list>{latest_rows}</div>
      </section>
      {render_home_directory(site, lang, current, by_route)}
      {gallery_strip(lang, include_apps="apps" in by_route)}
    </main>
    """
    desc = ("徐奕的编程、机器学习与数学笔记。浏览近期文章、开发工具和历年技术专题。"
            if lang == "zh" else "Yi Xu’s notes on programming, machine learning and mathematics. Explore recent articles, developer tools and the topic archives.")
    return layout(current, lang, "OmegaXYZ", body, desc, f"{'en' if lang == 'zh' else 'zh'}/", feature="scenes-v1")


TIMELINE = [
    {"date": "2026.5.27", "zh": "弃用阿里云，网站从 WordPress 下架，迁移到 GitHub + Cloudflare", "en": "Dropped Alibaba Cloud; retired WordPress and migrated to GitHub + Cloudflare"},
    {"date": "2023.3.29", "zh": "进入 AI 纪元", "en": "Entered the AI era"},
    {"date": "2022.1.24", "zh": "网站 UI 重新设计", "en": "Website UI redesigned"},
    {"date": "2021.6.16", "zh": "服务器优化与迁移（开发者服务器）", "en": "Server optimization and migration (developer server)"},
    {"date": "2020.2.5", "zh": "网站总访问量突破 100 万", "en": "Total site visits surpassed 1,000,000"},
    {"date": "2020.1.6", "zh": "网站配套微信小程序上线", "en": "Companion WeChat mini-program launched"},
    {"date": "2020.1.4", "zh": "服务器重置、数据库清理、冗余插件清理、HTTPS 配置", "en": "Server reset, database cleanup, plugin pruning, and HTTPS configured"},
    {"date": "2019.1.15", "zh": "网站速度提升，开启 Cache", "en": "Faster site; caching enabled"},
    {"date": "2018.5.3", "zh": "增加 IP BAN，提高反爬虫能力（2020.1.4 已下线）", "en": "Added IP banning to deter scrapers (retired 2020.1.4)"},
    {"date": "2018.3.28", "zh": "CSS 优化，进一步提高网站响应速度", "en": "CSS optimization for faster response times"},
    {"date": "2018.1.15", "zh": "增加文章评分功能，搜索关键字高亮显示", "en": "Added article ratings and search keyword highlighting"},
    {"date": "2018.1.9", "zh": "评论模块优化，增加网站订阅功能（2020.1.4 已下线）", "en": "Comment module improved; site subscriptions added (retired 2020.1.4)"},
    {"date": "2017.8.25", "zh": "文章采用 BY-NC-SA 4.0 授权", "en": "Articles licensed under CC BY-NC-SA 4.0"},
    {"date": "2017.7.27", "zh": "更换阿里云 ECS，实现网站整体迁移", "en": "Switched to Alibaba Cloud ECS; full site migration"},
    {"date": "2017.7.25", "zh": "建立 TuringXY（图灵技术域）微信公众号，并绑定网站，实现公众号全站搜索", "en": "Founded the TuringXY WeChat official account, linked to the site for full-site search"},
    {"date": "2017.4.18", "zh": "网站上线", "en": "Website went live"},
    {"date": "2017.4.12", "zh": "工信部备案成功", "en": "MIIT (ICP) filing approved"},
    {"date": "2017.4.6", "zh": "申请阿里云 ECS，制作网站并测试安装插件", "en": "Provisioned Alibaba Cloud ECS; built the site and tested plugins"},
    {"date": "2017.4.1", "zh": "申请 OmegaXYZ.com 域名并提交备案", "en": "Registered OmegaXYZ.com and submitted the ICP filing"},
]


def render_timeline_page(entry, lang):
    current = path_to_file(entry_path(entry, lang))
    other = "en" if lang == "zh" else "zh"
    title = entry[f"title_{lang}"]
    zh = lang == "zh"
    by_year = defaultdict(list)
    monthly = defaultdict(int)
    dated = sorted(((datetime.strptime(item["date"], "%Y.%m.%d").date(), item[lang]) for item in TIMELINE), reverse=True)
    for day, event in dated:
        by_year[day.year].append((day, event))
        monthly[day.year, day.month] += 1
    first, latest = min(by_year), max(by_year)
    peak = math.log1p(max(monthly.values()))
    bands, groups = [], []
    for year in range(latest, first - 1, -1):
        entries = by_year.get(year, [])
        # A common scale for all years. December is on the left, newest first.
        marks = []
        trace = ["M0 19"]
        for i in range(12):
            n = monthly.get((year, 12 - i), 0)
            x = 4 + i * 8
            marks.append(f'M{x} 24v2')
            if n:
                rise = 16 * math.log1p(n) / peak
                trace.append(f'H{x-3}l3 {-rise:.1f} 2 {rise+2:.1f} 1 -2')
        trace.append("H96")
        signal = (f'<svg viewBox="0 0 96 30" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
                  f'<path class="month-ticks" d="{" ".join(marks)}"/><path class="year-trace" d="{" ".join(trace)}"/></svg>')
        if not entries:
            bands.append(f'<span class="history-gap">{signal}<span>{year}</span></span>')
            continue
        n = len(entries)
        amount = f"{n} 条记录" if zh else f"{n} milestone" + ("s" if n != 1 else "")
        bands.append(f'<a href="#year-{year}" aria-label="{year} · {amount}">{signal}<span>{year}</span></a>')
        rows = []
        for day, event in entries:
            date_label = f"{day.month}月{day.day}日" if zh else f"{day:%b} {day.day:02d}"
            rows.append(f'<li class="history-event"><i class="history-pin" aria-hidden="true"></i>'
                        f'<time datetime="{day.isoformat()}">{date_label}</time><p>{esc(event)}</p></li>')
        groups.append(f'<section class="history-year" id="year-{year}" aria-labelledby="stamp-{year}">'
                      f'<header><h2 id="stamp-{year}">{year}</h2><small>{amount}</small></header>'
                      f'<ol>{"".join(rows)}</ol></section>')
    total = f"{len(dated)} 条记录" if zh else f"{len(dated)} milestones"
    body = f"""
    <main class="wrap timeline-page">
      <header class="history-title"><h1>{esc(title)}</h1><p><span>{first}–{latest}</span><i aria-hidden="true">/</i>{total}</p></header>
      <nav class="history-nav" aria-label="{"按年份跳转" if zh else "Jump to year"}">
        <div class="history-scale">{"".join(bands)}</div>
      </nav>
      <div class="history-log"><div class="history-spine" aria-hidden="true"><i></i></div>{"".join(groups)}</div>
    </main>
    """
    desc = ("从 2017 年建站至今，按时间了解 OmegaXYZ 的重要更新、内容改版和站点迁移。"
            if lang == "zh" else "Follow the history of OmegaXYZ from its launch in 2017 through site migrations, redesigns and publishing milestones.")
    return layout(current, lang, title, body, desc, entry_path(entry, other), feature="history", markdown_kind="page")


def entry_term_keys(entry):
    keys = []
    for kind, field in (("category", "categories"), ("tag", "tags")):
        for term in entry.get(field, []):
            slug = term.get("slug")
            if slug:
                keys.append((kind, slug))
    return keys


def related_index(entries):
    posts = [e for e in entries if e["type"] == "post"]
    keys = [sorted(set(entry_term_keys(e))) for e in posts]
    members = defaultdict(list)
    for i, terms in enumerate(keys):
        for key in terms:
            members[key].append(i)
    related = {}
    for i, terms in enumerate(keys):
        scores = defaultdict(float)
        for key in terms:
            weight = 1 / len(members[key])
            for j in members[key]:
                if j != i:
                    scores[j] += weight
        best = sorted(scores, key=lambda j: (scores[j], posts[j]["date"], -j), reverse=True)[:5]
        related[posts[i]["url"]] = [posts[j] for j in best]
    return related


def render_related_posts(entry, site, lang, current):
    if entry.get("type") != "post":
        return ""
    if "_related" not in site:
        site["_related"] = related_index(site["entries"])
    items = []
    for rank, candidate in enumerate(site["_related"][entry["url"]], start=1):
        href = rel_url(current, path_to_file(entry_path(candidate, lang)))
        day = esc(date_only(candidate["date"]))
        items.append(
            f'<li><a href="{href}"><span class="related-rank" aria-hidden="true">{rank:02d}</span>'
            f'<span class="related-title">{esc(candidate[f"title_{lang}"])}</span>'
            f'<time datetime="{day}">{day}</time></a></li>'
        )
    if not items:
        return ""
    return f'<section class="side-box related-box"><h2>{esc(I18N[lang]["related"])}</h2><ol class="related-list">{"".join(items)}</ol></section>'


def render_article_graph(entry, lang, site):
    zh = lang == "zh"
    posts, terms, nodes = article_graph_data(site)
    current = path_to_file(entry_path(entry, lang))
    data = {
        "terms": [{"name": term_label(t, lang), "slug": t["slug"], "cat": kind == "categories", "count": count}
                  for kind, t, count in terms],
        "nodes": [dict(node, title=p[f"title_{lang}"], date=date_only(p["date"]), url="/" + entry_path(p, lang))
                  for p, node in zip(posts, nodes)],
    }
    # Content-address the graph so HTML and data never disagree across deploys.
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    filename = "graph-" + hashlib.sha256(payload.encode()).hexdigest()[:12] + ".json"
    write(current.parent / filename, payload)
    cats = sorted(((i, t) for i, t in enumerate(data["terms"]) if t["cat"]), key=lambda p: (-p[1]["count"], p[1]["name"]))
    options = "".join(f'<option value="{i}">{esc(t["name"])} ({t["count"]})</option>' for i, t in cats)
    tr = lambda a, b: a if zh else b
    title = esc(entry[f"title_{lang}"])
    noscript = "".join(f'<li><a href="{esc(n["url"])}">{esc(n["title"])}</a></li>' for n in data["nodes"])
    tools = "".join(f'<button type="button" data-view="{key}" aria-label="{name}" title="{name}">{symbol}</button>'
                    for key, name, symbol in (("out", tr("缩小", "Zoom out"), "−"), ("reset", tr("复位视角", "Reset view"), "⟲"), ("in", tr("放大", "Zoom in"), "+")))
    body = f"""
    <main class="wrap graph-page" data-graph="{filename}">
      <header class="graph-heading"><div><h1>{title}</h1><p>{tr("每颗星是一篇文章。沿年份轨道回看笔记，循共享主题找到下一篇。","One star per article. Follow a year in orbit, or trace a shared topic to the next note.")}</p></div>
      <div class="graph-totals"><b>{len(posts)}</b> {tr("篇文章","articles")} <span>·</span> <b>{len(cats)}</b> {tr("个分类","categories")}</div></header>
      <section class="graph-workbench" hidden>
        <div class="graph-toolbar"><label>{tr("分类","Category")}<select data-graph-cat><option value="">{tr("所有分类","All categories")}</option>{options}</select></label>
        <label>{tr("查找文章","Find article")}<input type="search" data-graph-query placeholder="{tr("标题或主题","Title or topic")}"></label></div>
        <div class="graph-layout"><div class="graph-field" hidden>
          <div class="orbit-epoch">{tr("发文轨道","Publication orbits")}<b>{posts[-1]["date"][:4] if posts else ""} <i>→</i> {posts[0]["date"][:4] if posts else ""}</b></div>
          <div class="graph-stage" tabindex="0" role="group" aria-label="{tr("文章图谱，方向键旋转","Article graph, arrow keys rotate")}"></div>
          <a class="graph-picked" hidden></a><div class="graph-view">{tools}</div><span class="graph-caption"><i></i>{tr("共同主题","Shared topic")}</span></div>
          <aside class="graph-inspector"><div data-graph-detail></div></aside></div>
        <div class="graph-directory"><h2>{tr("文章索引","Article index")} <small data-graph-count></small></h2>
        <ul data-graph-results></ul><button class="graph-more" type="button" hidden>{tr("显示更多","Show more")}</button></div>
      </section>
      <p class="graph-status"><a href="/{lang}/archive/">{tr("浏览文章归档","Browse the article archive")}</a></p>
      <noscript><ul>{noscript}</ul></noscript>
    </main>"""
    return layout(current, lang, title, body, entry[f"excerpt_{lang}"], entry_path(entry, "en" if zh else "zh"), feature="article-graph")


def render_entry(entry, lang, legacy, site, sections=None, fragment=None, modified_day=None):
    if entry["type"] == "page" and entry["url"].strip("/") == "apps":
        current = path_to_file(entry_path(entry, lang))
        return layout(current, lang, entry[f"title_{lang}"], gallery_body(lang, entry[f"title_{lang}"]),
                      entry[f"excerpt_{lang}"], entry_path(entry, "en" if lang == "zh" else "zh"),
                      image=entry["thumbnail"], feature="app-gallery", markdown_kind="page")
    if entry["url"].strip("/") == "article-graph":
        return render_article_graph(entry, lang, site)
    if entry["url"].strip("/") == "comment":
        return render_comment_entry(entry, lang)
    if entry["url"].strip("/") == "friends":
        return render_friends_entry(entry, lang)
    if entry["url"].strip("/") == "makefriends":
        return render_makefriends_entry(entry, lang)
    if entry["url"].strip("/") == "webhistory":
        return render_timeline_page(entry, lang)
    current = path_to_file(entry_path(entry, lang))
    other = "en" if lang == "zh" else "zh"
    title = entry[f"title_{lang}"]
    content = fragment if fragment is not None else rewrite_content(entry[f"content_{lang}"], lang, current, legacy)
    if entry["type"] == "post":
        content, refs = add_sections(content)
        if sections is not None:
            sections.extend(refs)
    excerpt = entry[f"excerpt_{lang}"]
    if entry["type"] == "post":
        term_links = render_term_pills(entry, lang, current, None, None)
    else:
        term_links = render_term_pills(entry, lang, current, 8, 12)
    meta_html = entry_meta_html(entry, lang, include_author=entry.get("type") == "post")
    related = render_related_posts(entry, site, lang, current)
    markdown_kind = entry["type"] if syndication.editorial(entry) else ""
    tools = reader_tools(lang) if markdown_kind == "post" else ""
    discussion = render_giscus(entry, lang) + render_comments(entry, lang)
    og_image = entry.get("thumbnail") or first_image(entry)
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "datePublished": date_only(entry["date"]),
        "dateModified": modified_day or date_only(max(entry.get("modified") or entry["date"], entry["date"])),
        "author": {"@type": "Person", "name": "Yi Xu"},
        "publisher": {"@type": "Organization", "name": "OmegaXYZ",
                      "logo": {"@type": "ImageObject", "url": LOGO_URL}},
        "mainEntityOfPage": site_url_for_file(current),
    }
    if og_image:
        ld["image"] = og_image
    ld_json = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    slug = entry.get("slug", "")
    is_privacy_page = slug == "privacy" or slug.endswith("-privacy")
    page_class = {"comment": " donate-page"}.get(slug, "")
    if is_privacy_page:
        page_class += " layout-solo privacy-page"
    split_discussion = bool(related and discussion and not is_privacy_page)
    article_images = entry["type"] == "post" and bool(re.search(r"<img\b", content, re.I))
    if split_discussion:
        page_class += " post-with-discussion"
    sidebar_html = ""
    if not is_privacy_page:
        sidebar_html = f"""
      <aside class="sidebar">
        <section class="side-box"><h2>{esc(I18N[lang]['toc'])}</h2><nav data-toc aria-label="{esc(I18N[lang]['toc'])}"></nav></section>
        {related}
      </aside>"""
    body = f"""
    <main class="wrap layout{page_class}">
      <article class="article"{' data-post-reader' if entry["type"] == "post" else ''}>
        <div class="meta">{meta_html}</div>
        <h1>{esc(title)}</h1>
        {term_links}
        {f'<div class="reader-toolbar">{tools}</div>' if tools else ""}
        <div class="article-content"{' data-authored' if entry.get('_authored') else ''}>{content}</div>
        {tools}
        {"" if split_discussion else discussion}
      </article>
      {sidebar_html}
      {f'<div class="post-discussion">{discussion}</div>' if split_discussion else ""}
    </main>
    <script type="application/ld+json">{ld_json}</script>
    {shot_dialog(lang, article=True) if article_images else ""}
    """
    return layout(current, lang, title, body, excerpt, entry_path(entry, other), article_assets=True, image=og_image,
                  feature="article-contents" if entry.get("type") == "post" else "", markdown_kind=markdown_kind, article_images=article_images)


def render_comment_entry(entry, lang):
    current = path_to_file(entry_path(entry, lang))
    other = "en" if lang == "zh" else "zh"
    title = entry[f"title_{lang}"]
    desc = entry[f"excerpt_{lang}"] or title
    live_comments = render_giscus(entry, lang, discussion_url=SIGNAL_DISCUSSION_URL)
    archived_comments = render_comments(entry, lang, group_threads=True)
    if lang == "zh":
        intro = "想聊聊某篇文章，提个建议，或只是打声招呼？欢迎来信。"
        cv_label = "查看个人主页"
        comment_label = "发送信号"
        qr_label = "支持一下"
        alipay_label = "支付宝"
        wechat_label = "微信"
    else:
        intro = "Have a question about a note, an idea to share, or just want to say hello? Leave a message."
        cv_label = "View CV"
        comment_label = "Send a signal"
        qr_label = "Support"
        alipay_label = "Alipay"
        wechat_label = "WeChat"
    github_label = "去 GitHub 留言" if lang == "zh" else "Comment on GitHub"
    body = f"""
    <main class="wrap signal-page">
      <section class="signal-hero">
        <div>
          <div class="signal-title"><h1>{esc(title)}</h1>
            <svg viewBox="0 0 84 28" width="84" height="28" fill="none" aria-hidden="true"><path d="M1 16h18l4-5 5 10 7-18 7 22 6-13 4 4h23"/><circle cx="79" cy="16" r="2.5"/></svg>
          </div>
          <p>{esc(intro)}</p>
          <div class="signal-actions">
            <a class="signal-send" href="{SIGNAL_DISCUSSION_URL}" target="_blank" rel="noopener noreferrer"
               data-send-label="{esc(comment_label)}">{esc(github_label)}</a>
            <a class="signal-cv" href="https://cv.omegaxyz.com/" target="_blank" rel="noopener noreferrer">{esc(cv_label)} <span aria-hidden="true">↗</span></a>
          </div>
        </div>
        <details class="signal-support">
          <summary>{esc(qr_label)}</summary>
          <div class="signal-codes">
            <figure>
              <a href="{CDN}/2022/01/alipay.jpg" target="_blank" rel="noopener noreferrer"><img src="{CDN}/2022/01/alipay.jpg" width="1200" height="1800" alt="{"查看支付宝收款码原图" if lang == "zh" else "Open full-size Alipay code"}" loading="lazy" decoding="async"></a>
              <figcaption>{esc(alipay_label)}</figcaption>
            </figure>
            <figure>
              <a href="{CDN}/2022/01/wechat.jpg" target="_blank" rel="noopener noreferrer"><img src="{CDN}/2022/01/wechat.jpg" width="1242" height="1686" alt="{"查看微信收款码原图" if lang == "zh" else "Open full-size WeChat code"}" loading="lazy" decoding="async"></a>
              <figcaption>{esc(wechat_label)}</figcaption>
            </figure>
          </div>
        </details>
      </section>
      <div id="comments" class="signal-thread">
        {live_comments}
        {archived_comments}
      </div>
    </main>
    """
    body = "\n".join(line.rstrip() for line in body.splitlines())
    return layout(current, lang, title, body, desc, entry_path(entry, other), article_assets=True, feature="signal")


def render_friends_entry(entry, lang):
    current = path_to_file(entry_path(entry, lang))
    other = "en" if lang == "zh" else "zh"
    title = "友情链接" if lang == "zh" else "Friends"
    desc = "长期阅读、技术写作与知识分享的朋友链接。" if lang == "zh" else "A curated set of long-running blogs and technical communities."
    apply_label = "申请友链" if lang == "zh" else "Apply for a link"
    group_names = {"站点": "Sites", "个人博客": "Independent blogs", "退休": "Retired", "按钮": "Applications"}
    retired_label = "已退休" if lang == "zh" else "Retired"
    groups = []
    for category, label, url, logo in FRIEND_LINKS:
        if category not in groups:
            groups.append(category)
    sections = []
    channels = []
    for category in groups:
        cards = []
        for item_category, label, url, logo in FRIEND_LINKS:
            if item_category != category:
                continue
            card_logo = asset_url(logo) if logo else LOGO_URL
            if category == "按钮":
                href = rel_url(current, path_to_file(f"{lang}/makefriends/"))
                cards.append(f"""
                <a class="friend-card friend-action" href="{href}">
                  <img src="{LOGO_URL}" alt="" loading="lazy" width="52" height="52">
                  <div><h2>{esc(label)}</h2><p>{esc(desc)}</p></div>
                </a>
                """)
            elif url:
                cards.append(f"""
                <a class="friend-card" href="{esc(url)}" target="_blank" rel="noopener noreferrer">
                  <img src="{esc(card_logo)}" alt="" loading="lazy" width="52" height="52">
                  <div><h2>{esc(label)}</h2><p>{esc(url.replace('https://', '').replace('http://', '').strip('/'))}</p></div>
                  <span class="friend-go" aria-hidden="true">↗</span>
                </a>
                """)
            else:
                cards.append(f"""
                <article class="friend-card is-retired">
                  <img src="{esc(card_logo)}" alt="" loading="lazy" width="52" height="52">
                  <div><h2>{esc(label)}</h2><p>{esc(retired_label)}</p></div>
                </article>
                """)
        group_id = "links-" + esc(group_names.get(category, category).lower().replace(" ", "-"))
        name = esc(category if lang == "zh" else group_names.get(category, category))
        cells = '<i></i>' * len(cards)
        channels.append(f'<a href="#{group_id}"><span>{name}</span><span class="channel-cells" aria-hidden="true">{cells}</span><b>{len(cards)}</b></a>')
        sections.append(f"""
        <section class="friend-section" id="{group_id}">
          <div class="section-head"><h2>{name}</h2><span class="directory-count">{len(cards)}</span></div>
          <div class="friends-grid">{''.join(cards)}</div>
        </section>
        """)
    body = f"""
    <main class="friends-page directory-page">
      <header class="directory-mast"><div class="wrap directory-mast-inner">
        <div>
          <h1>{esc(title)}</h1>
          <p>{esc(desc)}</p>
          <a class="directory-apply" href="{rel_url(current, path_to_file(f'{lang}/makefriends/'))}">{esc(apply_label)} <span aria-hidden="true">→</span></a>
        </div>
        <nav class="directory-channels" aria-label="{'友链分组' if lang == 'zh' else 'Link groups'}">{''.join(channels)}</nav>
      </div></header>
      <div class="wrap directory-body">{''.join(sections)}</div>
    </main>
    """
    body = "\n".join(line.rstrip() for line in body.splitlines())
    return layout(current, lang, title, body, desc, entry_path(entry, other), markdown_kind="page")


def render_makefriends_entry(entry, lang):
    current = path_to_file(entry_path(entry, lang))
    other = "en" if lang == "zh" else "zh"
    title = entry[f"title_{lang}"]
    desc = entry[f"excerpt_{lang}"]
    live_comments = render_giscus(entry, lang)
    archived_comments = render_comments(entry, lang)
    if lang == "zh":
        intro = "欢迎独立博客和技术站点交换友链。"
        directory = "查看友情链接"
        add_title, apply_title = "添加本站链接", "提交你的站点"
        add_hint = "请先在你的友链页添加以下信息。"
        site_name, site_url, site_logo = "站点名称", "网址", "Logo"
        apply_hint = "通过下方的 GitHub 留言入口提交申请。审核通过后，你的站点就会出现在友链页。"
        details = ["站点名称和网址", "一句话介绍", "可公开访问的 Logo 图片链接"]
        optional = "可选：RSS 地址或联系方式"
    else:
        intro = "Independent blogs and technical sites are welcome to exchange links."
        directory = "View the link directory"
        add_title, apply_title = "Link to OmegaXYZ", "Send your site details"
        add_hint = "Add OmegaXYZ to your links page first."
        site_name, site_url, site_logo = "Site name", "URL", "Logo"
        apply_hint = "Apply via the GitHub comment link or form below. Once approved, your site will appear in the directory."
        details = ["Site name and URL", "A one-sentence description", "A public URL for your logo"]
        optional = "Optional: RSS feed or contact details"
    directory_url = rel_url(current, path_to_file(f"{lang}/friends/"))
    details_html = "".join(f"<li>{esc(item)}</li>" for item in details)
    body = f"""
    <main class="wrap band makefriends-page">
      <div class="makefriends-guide">
        <header class="makefriends-hero">
          <div><h1>{esc(title)}</h1><p>{esc(intro)}</p></div>
          <a class="makefriends-directory" href="{directory_url}">{esc(directory)} <span aria-hidden="true">→</span></a>
        </header>
        <div class="makefriends-steps">
          <section class="makefriends-grid" aria-labelledby="makefriends-add">
            <h2 id="makefriends-add" data-step="01">{esc(add_title)}</h2>
            <p>{esc(add_hint)}</p>
            <dl class="makefriends-record">
              <dt>{esc(site_name)}</dt><dd><strong>OmegaXYZ</strong></dd>
              <dt>{esc(site_url)}</dt><dd><a href="{SITE_URL}/">{SITE_URL}/</a></dd>
              <dt>{esc(site_logo)}</dt><dd><a href="{HOME_LOGO_URL}" target="_blank" rel="noopener noreferrer">{HOME_LOGO_URL}</a></dd>
            </dl>
          </section>
          <section class="makefriends-submit" aria-labelledby="makefriends-apply">
            <h2 id="makefriends-apply" data-step="02">{esc(apply_title)}</h2>
            <p>{esc(apply_hint)}</p>
            <ul>{details_html}</ul>
            <p class="makefriends-optional">{esc(optional)}</p>
          </section>
        </div>
      </div>
      {live_comments}
      {archived_comments}
    </main>
    """
    body = "\n".join(line.rstrip() for line in body.splitlines())
    return layout(current, lang, title, body, desc, entry_path(entry, other), markdown_kind="page")


COMMENT_EMOJIS = [
    "🦊", "🐱", "🐼", "🦉", "🐧", "🦁", "🐯", "🐨", "🐸", "🐙",
    "🦄", "🐝", "🦋", "🐬", "🦝", "🐺", "🦅", "🐢", "🦒", "🐳",
    "🦦", "🐰", "🐶", "🐭", "🦔", "🐹", "🦜", "🐲", "🦓", "🐮",
]


def comment_avatar(author):
    key = (author or "anon").strip().lower()
    digest = hashlib.md5(key.encode("utf-8")).hexdigest()
    emoji = COMMENT_EMOJIS[int(digest, 16) % len(COMMENT_EMOJIS)]
    hue = int(digest[8:14], 16) % 360
    return emoji, hue


def render_comments(entry, lang, group_threads=False):
    comments = entry["comments"]
    if not comments:
        return ""
    ids = {c.get("id") for c in comments}
    children = {}
    roots = []
    for c in comments:
        parent = c.get("parent") or 0
        if parent and parent in ids:
            children.setdefault(parent, []).append(c)
        else:
            roots.append(c)
    roots.sort(key=lambda item: item.get("date", ""), reverse=True)
    parts = [f'<section class="comments archived-comments"><h2>{esc(I18N[lang]["archived_comments"])} ({len(comments)})</h2>']

    def append_comment(c, depth=0):
        cls = f"comment depth-{min(depth, 3)}" + (" reply" if depth else "")
        name = esc(c["author"] or "Anonymous")
        author = f'<a href="{esc(c["url"])}" target="_blank" rel="nofollow noopener">{name}</a>' if c["url"] else name
        emoji, hue = comment_avatar(c["author"])
        parts.append(f"""
        <div class="{cls}" id="comment-{c['id']}">
          <div class="comment-avatar" aria-hidden="true" style="background:hsl({hue} 68% 84%)">{emoji}</div>
          <div class="comment-body">
            <div class="comment-head"><strong>{author}</strong><time>{esc(c['date'])}</time></div>
            <div class="comment-text">{c[f'content_{lang}']}</div>
          </div>
        </div>
        """)
        for child in children.get(c.get("id"), []):
            append_comment(child, depth + 1)

    for c in roots:
        if group_threads:
            parts.append('<div class="signal-topic">')
        append_comment(c)
        if group_threads:
            parts.append('</div>')
    if group_threads and len(roots) > 10:
        parts.append(f'<button type="button" class="signal-earlier" hidden>{"更早的留言" if lang == "zh" else "Earlier messages"} <span aria-hidden="true">↓</span></button>')
    parts.append("</section>")
    return "".join(parts)


def should_show_giscus(entry):
    return entry.get("type") == "post" or entry.get("url", "").strip("/") in {"comment", "makefriends"}


def should_show_comment_ip_card(entry):
    return SHOW_COMMENT_IP_CARD and (
        entry.get("type") == "post" or entry.get("url", "").strip("/") in {"comment", "makefriends"}
    )


def render_comment_ip_card(lang):
    return f"""
      <div class="comment-ip-card" data-ip-card>
        <strong>{esc(I18N[lang]["comment_ip_title"])}</strong>
        <span data-ip-status>{esc(I18N[lang]["comment_ip_loading"])}</span>
        <small>{esc(I18N[lang]["comment_ip_note"])}</small>
      </div>
    """


def render_giscus(entry, lang, discussion_url=None):
    show_giscus = should_show_giscus(entry)
    show_ip_card = should_show_comment_ip_card(entry)
    if not show_giscus and not show_ip_card:
        return ""
    heading = f'<h2>{esc(I18N[lang]["comments"])}</h2>'
    giscus_lang = "zh-CN" if lang == "zh" else "en"
    term = giscus_term_for_entry(entry)
    discussion_url = (discussion_url or entry.get("_discussion_url") or
                      "https://github.com/xyjigsaw/omegaxyz/discussions?discussions_q=" + quote(f"category:Comments {term}"))
    ip_card = render_comment_ip_card(lang) if show_ip_card else ""
    giscus = f"""
      <div class="mainland-comment-note" data-mainland-comment-note>
        <strong>{esc(I18N[lang]["comment_mainland_title"])}</strong>
        <p>{esc(I18N[lang]["comment_mainland_text"])}</p>
        <a class="button" href="{esc(discussion_url)}" target="_blank" rel="noopener noreferrer">{esc(I18N[lang]["comment_mainland_link"])}</a>
      </div>
      <a class="comment-discussion-link" data-global-discussion-link href="{esc(discussion_url)}" target="_blank" rel="noopener noreferrer" hidden>{esc(I18N[lang]["comment_mainland_link"])}</a>
      <div class="giscus" data-giscus-mount hidden></div>
    """ if show_giscus else ""
    return f"""
    <section class="comments giscus-comments"
             data-giscus-comments
             data-giscus-lang="{esc(giscus_lang)}"
             data-giscus-term="{esc(term)}">
      {heading}
      {ip_card}
      {giscus}
    </section>
    """


def archive_count_box(value, lang):
    icon = (
        '<span class="archive-count-icon" aria-hidden="true">'
        '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
        'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 3l8 4.5-8 4.5-8-4.5z"/><path d="M4 12l8 4.5 8-4.5"/>'
        '<path d="M4 16.5l8 4.5 8-4.5"/></svg></span>'
    )
    return (
        f'<div class="archive-count">{icon}'
        f'<span class="archive-count-body"><strong data-archive-count>{value}</strong>'
        f'<span>{esc(I18N[lang]["results"])}</span></span></div>'
    )


def archive_month_chart(posts, lang):
    if not posts:
        return ""
    months = defaultdict(int)
    totals = defaultdict(int)
    for entry in posts:
        month = date_only(entry["date"])[:7]
        months[month] += 1
        totals[int(month[:4])] += 1
    year = datetime.now(SITE_TIMEZONE).year
    options = []
    for y in range(max(year, max(totals)), min(year, min(totals)) - 1, -1):
        label = f"{y}（{totals[y]}）" if lang == "zh" else f"{y} ({totals[y]})"
        selected = " selected" if y == year else ""
        options.append(f'<option value="{y}"{selected}>{label}</option>')
    values = [months[f"{year}-{m:02}"] for m in range(1, 13)]
    peak = max(1, *values)
    bars = []
    for m, n in enumerate(values, 1):
        label = f"{year}-{m:02}：{n} 篇" if lang == "zh" else f"{year}-{m:02}: {n} posts"
        name = f"{m}月" if lang == "zh" else datetime(2000, m, 1).strftime("%b")
        bars.append(f'<li><button type="button" data-month="{m:02}" data-count="{n}" aria-pressed="false" disabled '
                    f'aria-label="{label}" title="{label}" style="--level:{n / peak:.4f}">'
                    f'<b>{n}</b><i aria-hidden="true"></i><span class="month-name">{name}</span>'
                    f'<span class="month-short">{m:02}</span></button></li>')
    title = "月度发文" if lang == "zh" else "Monthly posts"
    year_label = "图表年份（括号内为符合筛选条件的全年文章数）" if lang == "zh" else "Chart year (matching posts in the full year)"
    return f'''<section class="month-chart" aria-labelledby="month-heading"><div class="month-heading">
      <h2 id="month-heading">{title}</h2><span class="month-year"><select aria-label="{year_label}" data-chart-year disabled>{"".join(options)}</select></span>
      </div><ol aria-label="{title}">{"".join(bars)}</ol></section>'''


def search_terms(entry, lang):
    return " ".join(dict.fromkeys(term_label(t, language) for t in entry["tags"] + entry["categories"]
                                   for language in (lang, "en" if lang == "zh" else "zh")))


def archive_names(site, lang):
    # Share the search catalog's word boundaries without fetching the entire index.
    names = [p["name"] for p in products(lang, any(e["url"] == "apps/" for e in site["entries"]))]
    for key in ("categories", "tags"):
        for t in group_terms(site["entries"], key)[1].values():
            names.extend((term_label(t, lang), term_label(t, "en" if lang == "zh" else "zh"), t["slug"]))
    return esc(json.dumps(list(dict.fromkeys(names)), ensure_ascii=False))


def render_archive(site, lang):
    posts = sort_post_stream([e for e in site["entries"] if e["type"] == "post"])
    current = path_to_file(archive_path(lang))
    items = "".join(render_archive_item(e, lang, current, interactive=True) for e in posts)
    category_counts = {}
    tag_counts = {}
    for entry in posts:
        for term in entry["categories"]:
            key = term["slug"]
            category_counts.setdefault(key, term_info(term))
            category_counts[key]["count"] += 1
        for term in entry["tags"]:
            key = term["slug"]
            tag_counts.setdefault(key, term_info(term))
            tag_counts[key]["count"] += 1
    top_categories = sorted(category_counts.values(), key=lambda item: (-item["count"], term_label(item, lang).lower()))
    top_tags = sorted(tag_counts.values(), key=lambda item: (-item["count"], term_label(item, lang).lower()))
    all_chip = f'<button class="filter-chip is-active" type="button" data-archive-kind="" data-archive-term="" aria-pressed="true">{esc(I18N[lang]["filter_all"])}</button>'
    category_chips = "".join(
        f'<button class="filter-chip category-filter" type="button" data-archive-kind="category" data-archive-term="{esc(term["slug"])}" aria-pressed="false">{esc(term_label(term, lang))}<span>{term["count"]}</span></button>'
        for term in top_categories
    )
    tag_chips = "".join(
        f'<button class="filter-chip tag-filter" type="button" data-archive-kind="tag" data-archive-term="{esc(term["slug"])}" aria-pressed="false">{esc(term_label(term, lang))}<span>{term["count"]}</span></button>'
        for term in top_tags
    )
    body = f"""
    <main class="wrap band archive-page" data-archive data-search-names="{archive_names(site, lang)}">
      <div class="section-head">
        <div class="archive-heading"><h1>{esc(I18N[lang]["all_posts"])}</h1>
          <a class="archive-graph-link" href="/{lang}/article-graph/" aria-label="{"文章关联图谱" if lang == "zh" else "Article Graph"}" title="{"文章关联图谱" if lang == "zh" else "Article Graph"}">
            {_nav_icon('<ellipse cx="12" cy="12" rx="10" ry="5" transform="rotate(-34 12 12)"/><circle cx="12" cy="12" r="2"/><circle cx="19.8" cy="6.8" r="2" fill="currentColor"/>')}
            <span>{"文章关联图谱" if lang == "zh" else "Article Graph"}</span><b aria-hidden="true">{"图谱" if lang == "zh" else "Graph"}</b></a></div>
        {archive_count_box(len(posts), lang)}
        <p class="archive-description">{esc(I18N[lang]["latest_desc"])}</p>
      </div>
      <section class="archive-tools">
        <div class="archive-search">
          <input type="search" data-archive-query placeholder="{esc(I18N[lang]["archive_search_placeholder"])}" aria-label="{esc(I18N[lang]["search"])}">
        </div>
        <label class="archive-sort">
          <span>{esc(I18N[lang]["sort"])}</span>
          <select data-archive-sort aria-label="{esc(I18N[lang]["sort"])}">
            <option value="featured">{esc(I18N[lang]["pinned_first"])}</option>
            <option value="newest">{esc(I18N[lang]["sort_newest"])}</option>
            <option value="oldest">{esc(I18N[lang]["sort_oldest"])}</option>
            <option value="comments">{esc(I18N[lang]["sort_comments"])}</option>
            <option value="title">{esc(I18N[lang]["sort_title"])}</option>
          </select>
        </label>
      </section>
      <div class="archive-filter-frame">
        <section class="archive-filters" aria-label="{esc(I18N[lang]["all_posts"])}">
          <div class="filter-group filter-group-all">{all_chip}
            <button type="button" data-filter-panel="category" aria-controls="filter-categories">{I18N[lang]["categories"]} <span>{len(top_categories)}</span></button>
            <button type="button" data-filter-panel="tag" aria-controls="filter-tags">{I18N[lang]["tags"]} <span>{len(top_tags)}</span></button>
            <button type="button" data-expand-filter aria-expanded="false"></button>
          </div>
          <div class="filter-group" id="filter-categories">
            <h2>{esc(I18N[lang]["categories"])}</h2>
            <div>{category_chips}</div>
          </div>
          <div class="filter-group" id="filter-tags">
            <h2>{esc(I18N[lang]["tags"])}</h2>
            <div>{tag_chips}</div>
          </div>
        </section>
      </div>
      {archive_month_chart(posts, lang)}
      <div class="archive-list archive-index">{items}</div>
      <p class="archive-empty" data-archive-empty hidden>{esc(I18N[lang]["no_results"])}</p>
    </main>
    """
    desc = (f"浏览 OmegaXYZ 的 {len(posts)} 篇文章，按关键词、分类或标签筛选，并按日期、评论数或标题排序。"
            if lang == "zh" else f"Browse {len(posts)} OmegaXYZ articles. Filter by keyword, category or tag, and sort by date, comment count or title.")
    write(current, layout(current, lang, I18N[lang]["all_posts"], body, desc, archive_path("en" if lang == "zh" else "zh")))
    pages = max(1, math.ceil(len(posts) / 24))
    for page in range(2, pages + 1):
        render_redirect(archive_path(lang, page), archive_path(lang))


def render_archive_item(entry, lang, current, interactive=False):
    href = rel_url(current, path_to_file(entry_path(entry, lang)))
    pills = render_term_pills(entry, lang, current, 3, 4)
    if interactive:
        category_slugs = " ".join(t["slug"] for t in entry["categories"])
        tag_slugs = " ".join(t["slug"] for t in entry["tags"])
        attrs = (
            f' data-archive-item data-title="{esc(entry[f"title_{lang}"].lower())}"'
            f' data-date="{esc(entry["date"])}" data-entry-type="{esc(entry["type"])}"'
            f' data-comments="{entry_comment_count(entry)}"'
            f' data-pinned="{str(is_pinned(entry)).lower()}" data-pin-order="{post_pin_order(entry)}"'
            f' data-categories="{esc(category_slugs)}"'
            f' data-tags="{esc(tag_slugs)}"'
            f' data-search="{esc(entry[f"excerpt_{lang}"])}" data-topics="{esc(search_terms(entry, lang))}"'
        )
    else:
        attrs = ""
    summary = short_text(entry[f"excerpt_{lang}"], 150)
    summary_html = f"\n        <p>{esc(summary)}</p>" if summary else ""
    return f"""
    <article class="archive-item"{attrs}>
      <div class="archive-item-meta meta-row">{entry_meta_html(entry, lang)}</div>
      <div>
        <h2><a href="{href}">{esc(entry[f'title_{lang}'])}</a></h2>{summary_html}
        {pills}
      </div>
    </article>
    """


def render_pager(lang, current, page, pages):
    links = []
    if page > 1:
        links.append(f'<a class="pill" href="{rel_url(current, path_to_file(archive_path(lang, page - 1)))}">Previous</a>')
    if page < pages:
        links.append(f'<a class="pill" href="{rel_url(current, path_to_file(archive_path(lang, page + 1)))}">Next</a>')
    return f'<nav class="terms">{"".join(links)}</nav>' if links else ""


def render_pages_index(site, lang):
    current = path_to_file(f"{lang}/pages/")
    pages = [e for e in site["entries"] if e["type"] == "page"]
    groups = {key: [] for key in PAGE_GROUPS}
    for page in pages:
        key = page.get("page_group") or PAGE_ROUTE_GROUPS.get(page["url"].strip("/"), "site")
        groups[key].append(page)
    sections = []
    for key, members in groups.items():
        if not members and key != "site":
            continue
        cards = [(page["url"].strip("/"), render_page_card(site, page, lang, current)) for page in members]
        if key == "site":
            zh = lang == "zh"
            about = directory_link(site, "about", ABOUT_URL, "关于我" if zh else "About Me",
                                   "徐奕的研究、论文与项目。" if zh else "Yi Xu’s research, publications and projects.",
                                   meta='<span class="page-card-date">cv.omegaxyz.com</span>', external=True, full=True)
            cards.append((ABOUT_URL, about))
        priority = PAGE_DIRECTORY_ORDER.get(key, {})
        cards.sort(key=lambda card: priority.get(card[0], 0))
        sections.append(f'<section class="page-group" data-group="{key}" aria-labelledby="group-{key}">'
                        f'<h2 id="group-{key}">{esc(PAGE_GROUPS[key][lang])}</h2>'
                        f'<div class="page-card-grid">{"".join(markup for _, markup in cards)}</div></section>')
    body = f"""
    <main class="wrap band pages-page directory-page">
      <header class="section-head"><h1>{esc(I18N[lang]["all_pages"])}</h1><span class="directory-count">{len(pages)} {"个独立页面 · 1 个外链" if lang == "zh" else "standalone pages · 1 external link"}</span></header>
      <div class="directory-body">{''.join(sections)}</div>
    </main>"""
    desc = ("浏览 OmegaXYZ 的独立页面：应用介绍、学习导航、站点历史、友链与隐私政策。"
            if lang == "zh" else "Explore OmegaXYZ’s standalone pages: apps, study guides, site history, friends and privacy policies.")
    write(current, layout(current, lang, I18N[lang]["all_pages"], body, desc, f"{'en' if lang == 'zh' else 'zh'}/pages/"))


def group_terms(entries, key):
    grouped = defaultdict(list)
    representatives = {}
    for entry in entries:
        for term in entry[key]:
            slug = term["slug"]
            grouped[slug].append(entry)
            representatives[slug] = term
    return grouped, representatives


def render_terms(site, lang):
    names = archive_names(site, lang)
    tag_cloud_html = ""
    for kind, label in (("tag", "tags"), ("category", "categories")):
        grouped, representatives = group_terms(site["entries"], label)
        current = path_to_file(f"{lang}/{label}/")
        chips = []
        peaks = []
        for slug, entries in sorted(grouped.items(), key=lambda i: (-len(i[1]), term_label(representatives[i[0]], lang), i[0])):
            entries = sort_post_stream(entries)
            href = rel_url(current, path_to_file(term_path(kind, slug, lang)))
            display_label = term_label(representatives[slug], lang)
            count = sum(e["type"] == "post" for e in entries)
            peak = ""
            if kind == "category" and count:
                yearly = defaultdict(int)
                for e in entries:
                    if e["type"] == "post":
                        yearly[int(e["date"][:4])] += 1
                history = " ".join(f"{y}:{n}" for y, n in sorted(yearly.items()))
                peak = f' data-peak="{esc(slug)}" data-count="{count}" data-years="{history}"'
            if peak:
                peaks.append((count, display_label, href))
            chips.append(f'<a class="pill term-pill term-{kind}"{peak} href="{href}"><span>{esc(display_label)}</span><strong>{len(entries)}</strong></a>')
            term_current = path_to_file(term_path(kind, slug, lang))
            if kind == "category":
                tag_counts = {}
                for entry in entries:
                    for term in entry["tags"]:
                        tag_counts.setdefault(term["slug"], term_info(term))
                        tag_counts[term["slug"]]["count"] += 1
                top_tags = sorted(tag_counts.values(), key=lambda item: (-item["count"], term_label(item, lang).lower()))
                all_chip = f'<button class="filter-chip is-active" type="button" data-archive-kind="" data-archive-term="" aria-pressed="true">{esc(I18N[lang]["filter_all"])}</button>'
                tag_chips = "".join(
                    f'<button class="filter-chip tag-filter" type="button" data-archive-kind="tag" data-archive-term="{esc(term["slug"])}" aria-pressed="false">{esc(term_label(term, lang))}<span>{term["count"]}</span></button>'
                    for term in top_tags
                )
                items = "".join(render_archive_item(e, lang, term_current, interactive=True) for e in entries)
                body = f"""
                <main class="wrap band term-page" data-archive data-search-names="{names}">
                  <div class="section-head">
                    <div><h1>{esc(display_label)}</h1><p>{esc(I18N[lang]["categories"])} · {esc(I18N[lang]["filter_by_tag"])}</p></div>
                    {archive_count_box(len(entries), lang)}
                  </div>
                  <button type="button" class="filter-chip" data-through-clear hidden></button>
                  <section class="archive-tools">
                    <div class="archive-search">
                      <input type="search" data-archive-query placeholder="{esc(I18N[lang]["archive_search_placeholder"])}" aria-label="{esc(I18N[lang]["search"])}">
                    </div>
                    <label class="archive-sort">
                      <span>{esc(I18N[lang]["sort"])}</span>
                      <select data-archive-sort aria-label="{esc(I18N[lang]["sort"])}">
                        <option value="featured">{esc(I18N[lang]["pinned_first"])}</option>
            <option value="newest">{esc(I18N[lang]["sort_newest"])}</option>
                        <option value="oldest">{esc(I18N[lang]["sort_oldest"])}</option>
                        <option value="title">{esc(I18N[lang]["sort_title"])}</option>
                      </select>
                    </label>
                  </section>
                  <section class="archive-filters tag-only-filters" aria-label="{esc(I18N[lang]["tags"])}">
                    <div class="filter-group filter-group-all">{all_chip}</div>
                    <div class="filter-group">
                      <h2>{esc(I18N[lang]["tags"])}</h2>
                      <div>{tag_chips}</div>
                    </div>
                  </section>
                  <div class="archive-list archive-index">{items}</div>
                  <p class="archive-empty" data-archive-empty hidden>{esc(I18N[lang]["no_results"])}</p>
                </main>
                """
                body = "\n".join(line.rstrip() for line in body.splitlines())
            else:
                items = "".join(render_archive_item(e, lang, term_current) for e in entries)
                body = f'<main class="wrap band term-page"><div class="section-head"><h1>{esc(display_label)}</h1><p>{esc(I18N[lang][label])}</p></div><div class="archive-list">{items}</div></main>'
            newest = date_only(max(e["date"] for e in entries))
            desc = (f"浏览「{display_label}」{'分类' if kind == 'category' else '标签'}下的 {len(entries)} 篇内容，最近发布于 {newest}。"
                    if lang == "zh" else f"Explore {len(entries)} entries in the {display_label} {kind} on OmegaXYZ. Most recently published: {newest}.")
            suffix = ("分类" if kind == "category" else "标签") if lang == "zh" else kind.title()
            write(term_current, layout(term_current, lang, f"{display_label} {suffix}", body, desc, term_path(kind, slug, "en" if lang == "zh" else "zh")))
        cloud_html = "".join(chips)
        if kind == "tag":
            tag_cloud_html = cloud_html
            body = f'<main class="wrap band term-index"><div class="section-head"><h1>{esc(I18N[lang][label])}</h1></div><div class="terms term-cloud tag-cloud">{cloud_html}</div></main>'
        else:
            terrain_title = "文章地形" if lang == "zh" else "Article terrain"
            terrain_note = "每座山峰对应一个分类，峰高按文章数对数缩放。" if lang == "zh" else "One peak per category. Heights follow article counts on a logarithmic scale."
            reset = "复位视角" if lang == "zh" else "Reset view"
            pause = "暂停变色" if lang == "zh" else "Pause color cycle"
            play = "继续变色" if lang == "zh" else "Resume color cycle"
            orbit_label = "文章地形：用方向键旋转，回车进入所选分类" if lang == "zh" else "Article terrain: arrow keys rotate, Enter opens the selected category"
            leaders = sorted(peaks, key=lambda p: (-p[0], p[1]))[:5]
            annual = defaultdict(int)
            for e in site["entries"]:
                if e["type"] == "post":
                    annual[int(e["date"][:4])] += 1
            first, last = (min(annual), max(annual)) if annual else (0, 0)
            timeline = (f'<div class="terrain-timeline" data-years="{" ".join(f"{y}:{n}" for y, n in sorted(annual.items()))}" hidden>'
                        f'<label for="terrain-year">{"截至年份" if lang == "zh" else "Through year"} <output for="terrain-year">{last}</output></label>'
                        f'<input id="terrain-year" type="range" min="{first}" max="{last}" step="1" value="{last}">'
                        '<span data-terrain-total></span></div>') if annual else ""
            bars = "".join(
                f'<li><a href="{href}"><span>{esc(name)}</span><i style="--share:{count / leaders[0][0]:.4f}"></i><b>{count}</b></a></li>'
                for count, name, href in leaders
            )
            body = (
                '<main class="wrap band term-index atlas-index">'
                '<section class="terrain-plate">'
                f'<div class="terrain-titlebar"><h1>{terrain_title}</h1><div class="atlas-controls">'
                f'<button type="button" data-terrain-reset title="{reset}" aria-label="{reset}">'
                '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 12a9 9 0 1 1 9 9M3 4v8h8"/></svg></button>'
                f'<button type="button" data-terrain-pause data-resume="{play}" aria-label="{pause}" title="{pause}">'
                '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="pause-mark" d="M8 5v14M16 5v14"/>'
                '<path class="play-mark" d="m7 4 13 8-13 8z"/></svg></button></div></div><div class="atlas-field">'
                f'<div class="terrain-stage" data-scene="terrain" tabindex="0" role="group" aria-label="{orbit_label}" hidden>'
                '<a class="peak-label" data-peak-label draggable="false" hidden></a></div>'
                f'<div class="terrain-summary"><p>{"文章最多的分类" if lang == "zh" else "Categories by article count"}</p><ol>{bars}</ol></div>'
                f'<p class="atlas-note">{terrain_note}</p></div>{timeline}</section>'
                f'<div class="section-head"><h2>{esc(I18N[lang]["categories"])}</h2></div>'
                f'<div class="terms term-cloud category-cloud">{cloud_html}</div>'
                f'<div class="section-head term-index-sub" id="tags"><h2>{esc(I18N[lang]["tags"])}</h2></div>'
                f'<div class="terms term-cloud tag-cloud">{tag_cloud_html}</div>'
                '</main>'
            )
        desc = (f"按{I18N[lang][label]}浏览 OmegaXYZ：从 {len(grouped)} 个主题入口查找相关笔记与文章。"
                if lang == "zh" else f"Browse {len(grouped)} {label} on OmegaXYZ and find notes and articles on each topic.")
        write(current, layout(current, lang, I18N[lang][label], body, desc, f"{'en' if lang == 'zh' else 'zh'}/{label}/", feature="scenes-v1" if kind == "category" else ""))


def recent_links(site, lang, limit, bilingual=False):
    entries = sorted((e for e in site["entries"] if e["type"] == "post"), key=lambda e: e["date"], reverse=True)
    rows = []
    for entry in entries[:limit]:
        href = "/" + entry_path(entry, lang).strip("/") + "/"
        alternate = (f' data-en-href="/{esc(entry_path(entry, "en").strip("/"))}/" data-en-text="{esc(entry["title_en"])}"'
                     if bilingual else "")
        day = esc(date_only(entry["date"]))
        rows.append(f'<li><a href="{esc(href)}"{alternate}>{esc(entry[f"title_{lang}"])}</a><time datetime="{day}">{day}</time></li>')
    return "".join(rows)


def render_search(site, lang):
    current = path_to_file(f"{lang}/search/")
    index_file = OUT / f"{lang}/search-index.json"
    other = "zh" if lang == "en" else "en"
    index = []
    for entry in site["entries"]:
        index.append({
            "kind": entry["type"],
            "published": date_only(entry["date"]),
            "title": entry[f"title_{lang}"],
            "excerpt": entry[f"excerpt_{lang}"],
            "tags": search_terms(entry, lang),
            "url": "/" + entry_path(entry, lang).strip("/") + "/",
            **({"markdown": "/" + entry_path(entry, lang).strip("/") + "/index.md"} if syndication.editorial(entry) else {}),
        })
    for kind, key in (("category", "categories"), ("tag", "tags")):
        groups, terms = group_terms(site["entries"], key)
        for slug, members in groups.items():
            posts = sum(e["type"] == "post" for e in members)
            index.append({
                "kind": kind, "slug": slug, "title": term_label(terms[slug], lang),
                "alternate": term_label(terms[slug], other),
                "posts": posts, "pages": len(members) - posts,
                "url": "/" + term_path(kind, slug, lang),
            })
    write(index_file, json.dumps(index, ensure_ascii=False))
    filters = "".join(
        f'<button type="button" data-search-kind="{kind}" aria-pressed="{str(kind == "all").lower()}">'
        f'{zh if lang == "zh" else en} <span data-count>0</span></button>'
        for kind, zh, en in (("all", "全部", "All"), ("post", "文章", "Posts"), ("page", "页面", "Pages"),
                             ("category", "分类", "Categories"), ("tag", "标签", "Tags"), ("product", "产品", "Products"))
    )
    body = f"""
    <main class="wrap band search-page">
      <div class="section-head"><h1>{esc(I18N[lang]['search'])}</h1></div>
      <form class="search-box" role="search" action="/{lang}/search/" method="get" data-search="{rel_url(current, index_file)}" data-search-page>
        {product_shortcuts(site, lang)}
        <input type="search" name="q" enterkeyhint="search" placeholder="{esc(I18N[lang]['search'])}" aria-label="{esc(I18N[lang]['search'])}">
        <div class="search-types" role="group" aria-label="{'结果类型' if lang == 'zh' else 'Result type'}">{filters}</div>
        <div class="search-results" data-search-results></div>
      </form>
      <section class="recent-reading" data-search-recent>
        <h2>{esc(I18N[lang]["latest"])}</h2>
        <ol>{recent_links(site, lang, 5)}</ol>
      </section>
    </main>
    """
    desc = ("搜索 OmegaXYZ 的文章、页面、分类和标签。分类与标签可按中文或英文名称查找。"
            if lang == "zh" else "Search OmegaXYZ posts, pages, categories and tags. Find topics by their English or Chinese names.")
    write(current, layout(current, lang, I18N[lang]["search"], body, desc, f"{'en' if lang == 'zh' else 'zh'}/search/"))


def render_legacy_comments(entry, target):
    # A meta refresh drops WordPress comment fragments. With scripts disabled,
    # the old URL still has the real archived comments for native fragment navigation.
    current = path_to_file(entry["url"])
    href = rel_url(current, path_to_file(target))
    title = esc(entry["title_zh"])
    signal = entry["url"].strip("/") == "comment"
    write(current, f'''<!doctype html><html lang="zh"><head><meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <meta name="robots" content="noindex,follow"><link rel="canonical" href="{esc(site_url_for_file(path_to_file(target)))}">
      <title>{title} · OmegaXYZ</title><script>{legacy_navigation(href)}</script>
      <style>:root{{color-scheme:light dark;font:100%/1.55 system-ui}}main{{max-width:44rem;margin:auto;padding:1rem}}
      .comment{{display:flex;gap:.6rem;margin:1rem 0;scroll-margin:1rem}}.comment.reply{{margin-inline-start:1.5rem}}
      .comment-body{{min-width:0;overflow-wrap:anywhere}}time{{margin-inline-start:.5rem;font-size:.85em}}
      .comment-avatar{{align-self:flex-start;border-radius:50%;padding:.2rem}}</style></head>
      <body><main class="wrap{' signal-page' if signal else ''}"><h1>{title}</h1><a href="{esc(href)}">前往新版页面</a>
      <noscript>{render_comments(entry, "zh", group_threads=signal)}</noscript></main></body></html>''')


def legacy_navigation(href):
    return ('{const u=new URL(' + json.dumps(href) + ',location.href);u.search=location.search;'
            'const id=u.searchParams.get("replytocom");u.hash=location.hash||(/^\\d+$/.test(id)?"comment-"+id:"");'
            'if(id)u.searchParams.delete("replytocom");location.replace(u.href)}')


def render_redirect(path, target):
    file = path_to_file(path)
    target_file = path_to_file(target)
    href = rel_url(file, target_file)
    markup = (
        '<!doctype html><html lang="zh"><head><meta charset="utf-8">'
        f'<script>{legacy_navigation(href)}</script>'
        f'<noscript><meta http-equiv="refresh" content="0; url={href}"></noscript>'
        f'<link rel="canonical" href="{href}">'
        '</head><body></body></html>'
    )
    if file.exists():
        if file.read_text(encoding="utf-8") == markup:
            return
        raise ValueError(f"Redirect for {path} would overwrite an existing page: {file}")
    write(file, markup)


def copy_public():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(PUBLIC, OUT, dirs_exist_ok=True)
    write(OUT / ".nojekyll", "")
    write(OUT / "CNAME", "omegaxyz.com\n")


def render_reader_indexes(site, state):
    guide = ["# OmegaXYZ", "", "> 徐奕的技术与研究笔记。Technical and research notes by Yi Xu.",
             "", "Each catalog lists posts by publication date. Use the Markdown URL for the article text.",
             "Search indexes also list standalone pages and their Markdown links where available.", ""]
    for lang, label, other in (("zh", "中文", "en"), ("en", "English", "zh")):
        base = f"{SITE_URL}/{lang}/"
        guide.extend([f"## {label}", "", f"- [Articles]({base}articles.json)",
                      f"- [Posts, pages and topics]({base}search-index.json)",
                      f"- [RSS]({base}rss.xml)", f"- [Atom]({base}atom.xml)", ""])
        articles = []
        for e in site["entries"]:
            if e["type"] != "post":
                continue
            path = entry_path(e, lang)
            url = SITE_URL + "/" + path
            articles.append({
                "title": e["title_" + lang], "summary": e["excerpt_" + lang],
                "published": date_only(e["date"]), "updated": edition_day(state[path]),
                "url": url, "markdown": url + "index.md",
                "alternate": SITE_URL + "/" + entry_path(e, other),
                "categories": [term_label(t, lang) for t in e["categories"]],
                "tags": [term_label(t, lang) for t in e["tags"]],
            })
        write(OUT / lang / "articles.json", json.dumps(articles, ensure_ascii=False, separators=(",", ":")))
    write(OUT / "llms.txt", "\n".join(guide))


def render_site_index_files(site, state):
    lastmod = {}
    for entry in site["entries"]:
        for lang in ("zh", "en"):
            url = site_url_for_file(path_to_file(entry_path(entry, lang)))
            stamp = state.get(url.removeprefix(SITE_URL + "/"))
            lastmod[url] = (edition_day(stamp) if stamp else
                            date_only(max(entry.get("modified") or entry["date"], entry["date"])))
    rows = []
    for file in sorted(OUT.rglob("*.html")):
        if file.relative_to(OUT).parts[0] not in ("zh", "en"):
            continue
        head = file.read_text(encoding="utf-8", errors="ignore").partition("</head>")[0].lower()
        if 'http-equiv="refresh"' in head or 'name="robots" content="noindex"' in head:
            continue
        url = site_url_for_file(file)
        mod = lastmod.get(url)
        if mod:
            rows.append(f"  <url><loc>{esc(url)}</loc><lastmod>{esc(mod)}</lastmod></url>")
        else:
            rows.append(f"  <url><loc>{esc(url)}</loc></url>")
    xml_urls = "\n".join(rows)
    write(OUT / "sitemap.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{xml_urls}
</urlset>
""")


def render_404(site):
    css = f"/assets/site.css?v={ASSET_VERSION}"
    js = f"/assets/site.js?v={ASSET_VERSION}"
    latest_items = recent_links(site, "zh", 8, bilingual=True)
    write(OUT / "404.html", f"""<!doctype html>
<html lang="zh" data-not-found>
<head>
  <meta charset="utf-8">
  <script>
    if (location.pathname.startsWith("/wp-content/uploads/")) {{
      location.replace("{CDN}/"+location.pathname.slice("/wp-content/uploads/".length)+location.search+location.hash);
    }} else if (location.pathname==="/index.php" && location.search) {{
      location.replace("/"+location.search+location.hash);
    }}
  </script>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="preconnect" href="https://cdn.omegaxyz.com">
  <link rel="preconnect" href="https://cv.omegaxyz.com">
  {THEME_SCRIPT}
  {ADSENSE_SCRIPT}
  <title>404 · OmegaXYZ</title>
  <meta name="robots" content="noindex">
  <meta name="theme-color" content="#008d98">
  <link rel="icon" href="{FAVICON_URL}" type="image/png">
  <link rel="stylesheet" href="{css}">
</head>
<body>
  <header class="site-header">
    <nav class="nav">
      <a class="brand" href="/zh/" data-en-href="/en/">
        <img src="{NAV_LOGO_URL}" alt="" width="40" height="40">
        <span class="brand-text"><strong>OmegaXYZ</strong></span>
      </a>
      <div class="nav-links">
        <a href="/zh/" data-en-href="/en/" data-en-text="Home">主页</a>
      </div>
    </nav>
  </header>
  <main class="wrap">
    <section class="hero">
      <p class="hero-kicker">404</p>
      <h1 class="hero-line notfound-title" data-en-text="Page not found">页面走丢了</h1>
      <p class="notfound-msg" data-en-text="This page may have been moved or removed.">这个链接可能已被移动或删除。</p>
      <div class="hero-actions">
        <a class="button primary" href="/zh/" data-en-href="/en/" data-en-text="Back to home">返回首页</a>
        <noscript><a href="/en/">English home</a></noscript>
      </div>
      <form class="search-box notfound-search" role="search" action="/zh/search/" data-en-action="/en/search/" method="get" data-search="/zh/search-index.json" data-search-en="/en/search-index.json">
        {product_shortcuts(site, "zh")}{product_shortcuts(site, "en")}
        <input type="search" name="q" enterkeyhint="search" placeholder="{esc(I18N['zh']['search_placeholder'])}" aria-label="搜索">
        <div class="search-results" data-search-results></div>
      </form>
    </section>
    <section class="notfound-latest recent-reading">
      <h2 data-en-text="Latest posts">最新文章</h2>
      <ol>{latest_items}</ol>
    </section>
  </main>
  <script src="{js}"></script>
</body>
</html>
""")


def render_root_redirect(legacy):
    canonical = SITE_URL.rstrip("/") + "/zh/"
    ids = {k[3:]: v["zh"].removeprefix("zh/") for k, v in legacy.items() if k.startswith("?p=")}
    encoded_ids = json.dumps(ids, separators=(",", ":")).replace("<", "\\u003c")
    write(OUT / "index.html", (
        '<!doctype html><html lang="zh"><head><meta charset="utf-8">'
        '<title>OmegaXYZ</title>'
        f'<link rel="canonical" href="{canonical}">'
        '<noscript><meta http-equiv="refresh" content="0; url=zh/"></noscript>'
        '<script>(function(){var l;try{l=localStorage.getItem("lang")}catch(e){}'
        'if(l!=="zh"&&l!=="en")l=String(navigator.language||"").toLowerCase().indexOf("en")===0?"en":"zh";'
        f'const ids={encoded_ids};'
        'const p=new URLSearchParams(location.search),id=p.get("p")||p.get("page_id"),feed=p.get("feed");'
        'let path="/"+l+"/";if(id){path=Object.hasOwn(ids,id)?path+ids[id]:"/404.html";p.delete("p");p.delete("page_id")}'
        'else if(p.has("s")){path+="search/";p.set("q",p.get("s"));p.delete("s")}'
        'else if(["rss","rss2","atom","comments-rss2"].includes(feed)){'
        'path=feed==="comments-rss2"?"/comments/rss.xml":path+(feed==="atom"?"atom.xml":"rss.xml");p.delete("feed")}'
        'const reply=p.get("replytocom"),hash=location.hash||(/^\\d+$/.test(reply)?"#comment-"+reply:"");'
        'p.delete("replytocom");location.replace(path+(p.size?"?"+p:"")+hash);})();</script>'
        '</head><body></body></html>'
    ))


def edition_day(stamp):
    return syndication.timestamp(stamp[1]).astimezone(SITE_TIMEZONE).date().isoformat()


def main():
    site = load_site()
    legacy = build_legacy_map(site)
    copy_public()
    for lang in ("zh", "en"):
        write(path_to_file(f"{lang}/"), render_home(site, lang))
        render_pages_index(site, lang)
        render_terms(site, lang)
        render_search(site, lang)
    render_root_redirect(legacy)
    state_file = ROOT / "data/feed-state.json"
    previous = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    state, rows = {}, {"zh": [], "en": []}
    now = datetime.now(timezone.utc).replace(microsecond=0)
    for entry in site["entries"]:
        for lang in ("zh", "en"):
            current = path_to_file(entry_path(entry, lang))
            sections = []
            canonical = site_url_for_file(current)
            editorial = syndication.editorial(entry)
            selector = syndication.SPECIAL_BODIES.get(entry["url"].strip("/"))
            key = canonical.removeprefix(SITE_URL + "/")
            stamp = fragment = None
            if editorial and not selector:
                stamp = syndication.edition_stamp(entry, lang, None, previous.get(key), bool(previous), now)
                if "_markdown" not in entry:
                    fragment = rewrite_content(entry[f"content_{lang}"], lang, current, legacy)
            page = render_entry(entry, lang, legacy, site, sections, fragment, edition_day(stamp) if stamp else None)
            write(current, page)
            if editorial:
                if selector:
                    body = syndication.special_body(page, selector, canonical)
                    stamp = syndication.edition_stamp(entry, lang, body, previous.get(key), bool(previous), now)
                elif "_markdown" in entry:
                    body = syndication.authored_markdown(entry["_markdown"][lang],
                        lambda value: urljoin(canonical, rewrite_url(value, lang, current, legacy)))
                else:
                    body = syndication.markdown_body(fragment, canonical)
                doc, row = syndication.record(entry, lang, canonical, body, stamp, sections)
                write(current.with_name("index.md"), doc)
                state[key] = stamp
                rows[lang].append(row)
        if entry["comments"]:
            render_legacy_comments(entry, entry_path(entry, "zh"))
        else:
            render_redirect(entry["url"], entry_path(entry, "zh"))
    for lang in ("zh", "en"):
        render_archive(site, lang)
        for name, xml in syndication.feeds(rows[lang], lang, SITE_URL).items():
            write(OUT / lang / name, xml)
            if lang == "zh":
                aliases = ("feed", "feed/rss2") if name == "rss.xml" else ("feed/atom",)
                for alias in aliases:
                    write(OUT / alias / "index.html", xml)
    comments_xml = syndication.archived_comment_feed(site["entries"], SITE_URL)
    write(OUT / "comments/rss.xml", comments_xml)
    write(OUT / "comments/feed/index.html", comments_xml)
    for old, article in RETIRED_LINKS.items():
        write(path_to_file(old.strip("/")), '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex">'
              '<meta name="viewport" content="width=device-width, initial-scale=1"><title>Archived tool · OmegaXYZ</title>'
              f'<main><h1>旧服务已下线 · Service retired</h1><p><a href="/zh/{article}">阅读相关文章</a>'
              f' · <a lang="en" href="/en/{article}">Read the original article</a></p></main>')
    for old, routes in legacy.items():
        if old.startswith(("category/", "tag/")):
            render_redirect(old, routes["zh"])
    render_redirect("archive/", "zh/archive/")
    render_reader_indexes(site, state)
    render_site_index_files(site, state)
    render_404(site)
    if os.environ.get("WRITE_FEED_STATE") == "1":
        # One line per edition keeps automated metadata changes easy to review.
        lines = [f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(state[k])}" for k in sorted(state)]
        write(state_file, "{\n" + ",\n".join(lines) + "\n}\n")
    print(f"built {OUT}")


if __name__ == "__main__":
    main()
