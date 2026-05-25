"""
模板渲染器 + 状态管理器

负责渲染 HTML 模板，支持变量替换。
模板内容从 html_templates/ 目录的独立文件中读取。
合并自: templates/renderer.py, templates/state_manager.py
"""

import html as html_module
import hashlib
import json
from pathlib import Path
from typing import Dict, List, Any, Optional

# ── 状态管理器 ──────────────────────────────────────────────

_cache: dict = {}


def _get_state_manager_js() -> str:
    """读取 state_manager.js 文件内容（带缓存）"""
    if "state_manager_js" not in _cache:
        js_path = Path(__file__).parent / "html_templates" / "state_manager.js"
        _cache["state_manager_js"] = js_path.read_text(encoding="utf-8")
    return _cache["state_manager_js"]


def get_state_manager_code(doc_id: str) -> str:
    """获取状态管理器代码，并替换文档 ID"""
    js = _get_state_manager_js()
    return js.replace("__DOC_ID__", doc_id)


# ── 模板渲染器 ──────────────────────────────────────────────


class TemplateRenderer:
    """模板渲染器"""

    _file_cache: Dict[str, str] = {}

    def __init__(self):
        self.html_dir = Path(__file__).parent / "html_templates"

    def _read_file(self, name: str) -> str:
        """读取模板文件（带缓存）"""
        if name not in self._file_cache:
            path = self.html_dir / name
            self._file_cache[name] = path.read_text(encoding="utf-8")
        return self._file_cache[name]

    def _assemble_chapter_html(self, state_manager_code: str) -> str:
        """组装章节页面 HTML"""
        common_css = self._read_file("common.css")
        chapter_css = self._read_file("chapter.css")
        common_js_raw = self._read_file("common.js")
        chapter_js = self._read_file("chapter.js")
        chapter_html = self._read_file("chapter.html")

        common_js = common_js_raw.replace("__STATE_MANAGER_CODE__", state_manager_code)

        html = chapter_html
        html = html.replace("<!--COMMON_CSS-->", common_css)
        html = html.replace("<!--CHAPTER_CSS-->", chapter_css)
        html = html.replace("<!--COMMON_JS-->", common_js)
        html = html.replace("<!--CHAPTER_JS-->", chapter_js)
        return html

    def _assemble_index_html(self, state_manager_code: str) -> str:
        """组装索引页面 HTML"""
        common_css = self._read_file("common.css")
        index_css = self._read_file("index.css")
        common_js_raw = self._read_file("common.js")
        index_js = self._read_file("index.js")
        index_html = self._read_file("index.html")

        common_js = common_js_raw.replace("__STATE_MANAGER_CODE__", state_manager_code)

        html = index_html
        html = html.replace("<!--COMMON_CSS-->", common_css)
        html = html.replace("<!--INDEX_CSS-->", index_css)
        html = html.replace("<!--COMMON_JS-->", common_js)
        html = html.replace("<!--INDEX_JS-->", index_js)
        return html

    def render_single_file(
        self,
        title: str,
        count: int,
        pairs_json: str,
        titles_json: str,
        state_manager_code: str,
        orientation: str,
    ) -> str:
        """渲染单文件模板"""
        html_out = self._assemble_chapter_html(state_manager_code)
        html_out = html_out.replace("__TITLE__", html_module.escape(title))
        html_out = html_out.replace("__COUNT__", str(count))
        html_out = html_out.replace("__PAIRS_JSON__", pairs_json)
        html_out = html_out.replace("__TITLES_JSON__", titles_json)
        html_out = html_out.replace("__ORIENTATION__", orientation)
        return html_out

    def render_chapter(
        self,
        title: str,
        count: int,
        pairs_json: str,
        titles_json: str,
        state_manager_code: str,
        orientation: str,
        nav_html: str,
        nav_info: Optional[Dict] = None,
        page_title: Optional[str] = None,
    ) -> str:
        """渲染章节模板（包含导航）"""
        html_out = self._assemble_chapter_html(state_manager_code)
        html_out = html_out.replace("__PAGE_TITLE__", html_module.escape(page_title or title))
        html_out = html_out.replace("__TITLE__", html_module.escape(title))
        html_out = html_out.replace("__COUNT__", str(count))
        html_out = html_out.replace("__PAIRS_JSON__", pairs_json)
        html_out = html_out.replace("__TITLES_JSON__", titles_json)
        html_out = html_out.replace("__ORIENTATION__", orientation)

        if nav_info:
            html_out = html_out.replace(
                "__PREV_CHAPTER_URL__", nav_info.get("prev_chapter_url", "#")
            )
            html_out = html_out.replace(
                "__NEXT_CHAPTER_URL__", nav_info.get("next_chapter_url", "#")
            )
            html_out = html_out.replace("__PREV_VOLUME_URL__", nav_info.get("prev_volume_url", "#"))
            html_out = html_out.replace("__NEXT_VOLUME_URL__", nav_info.get("next_volume_url", "#"))
            html_out = html_out.replace("__INDEX_URL__", nav_info.get("index_url", "#"))

        header_end = html_out.find('<div class="header">')
        if header_end != -1:
            header_end = html_out.find("</div>", header_end) + 6
            html_out = html_out[:header_end] + nav_html + html_out[header_end:]

        return html_out

    def render_index(self, index_data: List[Dict[str, Any]], catalog_title: str = "书目目录") -> str:
        """渲染索引模板（书目目录）

        Args:
            index_data: 作品/卷/章 层级数据
            catalog_title: 书目/文库名称（如 meta.title），显示在页面标题中
        """
        index_json = json.dumps(index_data, ensure_ascii=False, sort_keys=True)
        doc_id = hashlib.sha1(index_json.encode("utf-8")).hexdigest()[:10]

        state_manager_code = get_state_manager_code(doc_id)
        index_data_json = json.dumps(index_data, ensure_ascii=False)

        # 统计作品/卷/章节数量
        total_works = len(index_data)
        total_volumes = sum(len(w.get("volumes", {})) for w in index_data)
        total_chapters = sum(
            len(v.get("chapters", []))
            for w in index_data
            for v in w.get("volumes", {}).values()
        )

        html_out = self._assemble_index_html(state_manager_code)
        html_out = html_out.replace("__TITLE__", html_module.escape(catalog_title))
        html_out = html_out.replace(
            "__DESCRIPTION__",
            f"{html_module.escape(catalog_title)} — 共 {total_works} 部作品 · {total_volumes} 卷 · {total_chapters} 章"
        )
        html_out = html_out.replace("__INDEX_DATA__", index_data_json)

        return html_out

    def _assemble_book_page_html(self) -> str:
        """组装书页 HTML"""
        common_css = self._read_file("common.css")
        book_css = self._read_file("book_page.css")
        book_html = self._read_file("book_page.html")
        html = book_html
        html = html.replace("<!--COMMON_CSS-->", common_css)
        html = html.replace("<!--BOOK_PAGE_CSS-->", book_css)
        return html

    def render_book_page(
        self,
        book_title: str,
        author: str = "",
        description: str = "",
        cover_url: str = "",
        publisher: str = "",
        status: str = "",
        word_count: str = "",
        tags: Optional[List[str]] = None,
        vol_count: int = 0,
        chapter_count: int = 0,
        anime_adapted: bool = False,
        toc_url: str = "toc.html",
        library_url: str = "../index.html",
    ) -> str:
        """渲染书页（作品首页，含封面、简介、操作按钮）"""
        doc_id = hashlib.sha1(book_title.encode("utf-8")).hexdigest()[:10]
        state_code = get_state_manager_code(doc_id)

        html_out = self._assemble_book_page_html()
        html_out = html_out.replace("__STATE_MANAGER_CODE__", state_code)
        html_out = html_out.replace("__BOOK_TITLE__", html_module.escape(book_title))

        if author:
            html_out = html_out.replace("__AUTHOR__", html_module.escape(author))
        else:
            html_out = html_out.replace("__AUTHOR__", "未知作者")

        if description:
            html_out = html_out.replace("__DESCRIPTION__", html_module.escape(description))
        else:
            html_out = html_out.replace("__DESCRIPTION__", "暂无简介")

        if cover_url:
            html_out = html_out.replace("__COVER_URL__", cover_url)
        else:
            # 无封面时用占位图
            html_out = html_out.replace(
                "__COVER_URL__",
                "data:image/svg+xml,"
                "<svg xmlns='http://www.w3.org/2000/svg' width='300' height='400'><rect fill='%23111827' width='300' height='400'/><text x='150' y='200' text-anchor='middle' fill='%2394a3b8' font-size='14'>暂无封面</text></svg>"
            )

        html_out = html_out.replace("__PUBLISHER__", html_module.escape(publisher or "未分类"))
        html_out = html_out.replace("__STATUS__", html_module.escape(status or "未知"))
        html_out = html_out.replace("__WORD_COUNT__", word_count or "-")
        html_out = html_out.replace("__VOL_COUNT__", str(vol_count))
        html_out = html_out.replace("__CHAPTER_COUNT__", str(chapter_count))

        html_out = html_out.replace("__LIBRARY_URL__", library_url)
        html_out = html_out.replace("__TOC_URL__", toc_url)

        # 动画化标签
        anime_tag = ""
        if anime_adapted:
            anime_tag = '<span class="bp-anime-badge">🎬 已动画化</span>'
        html_out = html_out.replace("__ANIME_TAG__", anime_tag)

        # Tags
        tags_html = ""
        if tags:
            tags_html = "".join(
                f'<span class="bp-tag">{html_module.escape(t)}</span>' for t in tags
            )
        html_out = html_out.replace("__TAGS_HTML__", tags_html)

        return html_out
