#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
部署脚本 — 将构建产物打包为可直接发布到 Novel 站点的格式

解决的问题：
  - build_all.py 将所有作品混在同一个 output/ 目录（volumes/ 混合）
  - 原始 index.html 链接到 2580/index.html 等不存在的路径
  - 服务器上冗余的完整仓库克隆

本脚本：
  1. 为每部作品分别构建到独立子目录
  2. 生成主索引页面（作品列表）+ 每部作品的索引页
  3. 打包为 tar.gz 或直接推送到服务器

服务器结构（部署后）：
  /opt/docker/novels/          # ← 新目录，干净精简
  ├── index.html               # 主索引（作品列表）
  ├── 2580/                    # 作品 ID
  │   ├── index.html           # 卷/章索引
  │   ├── config.json
  │   ├── volumes/vol_001/...  # 章节页面
  │   ├── volumes/vol_002/...
  │   └── images/...           # 插图
  └── 2930/
      └── ...

用法：
    python scripts/deploy.py                                    # 构建并打包所有作品
    python scripts/deploy.py --books 2580 2930                   # 仅指定作品
    python scripts/deploy.py --data-root data --deploy-dir deploy  # 自定义路径
    python scripts/deploy.py --push                              # 打包后推送到服务器
    python scripts/deploy.py --push --host user@host --to /opt/docker/novels
"""

import sys
import os
import json
import logging
import argparse
import subprocess
import tarfile
import tempfile
import shutil
from pathlib import Path
from typing import List, Optional

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8",
)
logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────
#  作品发现
# ──────────────────────────────────────────────


def discover_books(data_root: Path) -> List[str]:
    """从 data/ 下发现可用的 book_id"""
    books = set()

    # catalogs/*.json
    catalogs_dir = data_root / "catalogs"
    if catalogs_dir.exists():
        for f in catalogs_dir.glob("*.json"):
            book_id = f.stem
            if book_id.isdigit():
                books.add(book_id)

    # chapters/*
    chapters_dir = data_root / "chapters"
    if chapters_dir.exists():
        for d in chapters_dir.iterdir():
            if d.is_dir() and d.name.isdigit():
                books.add(d.name)

    # novel_*
    for d in data_root.iterdir():
        if d.is_dir() and d.name.startswith("novel_") and d.name[5:].isdigit():
            books.add(d.name[5:])

    return sorted(books, key=int)


def load_catalog(data_root: Path, book_id: str) -> Optional[dict]:
    """读取 catalog JSON"""
    for candidate in [
        data_root / "catalogs" / f"{book_id}.json",
        data_root / "catalogs" / f"{book_id}.json",
    ]:
        if candidate.exists():
            try:
                with open(candidate, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
    return None


# ──────────────────────────────────────────────
#  构建单部作品
# ──────────────────────────────────────────────


def build_book(
    data_root: Path,
    book_id: str,
    output_dir: Path,
    copy_images: bool = True,
) -> bool:
    """构建一部作品到指定输出目录"""
    try:
        from parallel_text_viewer.core import build_from_data, BuildOptions

        result = build_from_data(
            BuildOptions(
                data_root=data_root,
                output_dir=output_dir,
                book_id=book_id,
                validate_config=False,
                copy_images=copy_images,
                preserve_image_structure=True,
                search_recursive_images=False,
            )
        )

        if result.success:
            logger.info(f"  ✓ {book_id} 构建成功 → {output_dir}")
            return True
        else:
            logger.error(f"  ✗ {book_id} 构建失败")
            for err in result.errors:
                logger.error(f"    - {err}")
            return False

    except Exception as e:
        logger.error(f"  ✗ {book_id} 构建异常: {e}")
        import traceback

        traceback.print_exc()
        return False


# ──────────────────────────────────────────────
#  生成主索引页面
# ──────────────────────────────────────────────


def generate_master_index(deploy_dir: Path, book_ids: List[str], data_root: Path) -> Path:
    """生成作品列表主索引页"""
    entries = []
    for book_id in book_ids:
        catalog = load_catalog(data_root, book_id)
        title = (catalog or {}).get("title", "") or f"作品 #{book_id}"
        author = (catalog or {}).get("author", "")
        description = (catalog or {}).get("description", "")

        # 获取该作品有多少卷
        vol_count = 0
        ch_count = 0
        index_path = deploy_dir / book_id / "config.json"
        if index_path.exists():
            try:
                with open(index_path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                for w in cfg.get("works", []):
                    for v in w.get("volumes", []):
                        vol_count += 1
                        ch_count += len(v.get("chapters", []))
            except Exception:
                pass

        author_html = f'<span class="author">{author}</span>' if author else ""
        desc_html = f'<p class="desc">{description}</p>' if description else ""
        counts_html = (
            f'<span class="counts">{vol_count} 卷 · {ch_count} 章</span>' if vol_count else ""
        )

        entries.append(f"""  <li>
    <a href="{book_id}/index.html">
      <span class="book-title">{title}</span>
      <span class="book-id">#{book_id}</span>
      {author_html}
      {counts_html}
    </a>
    {desc_html}
  </li>""")

    index_html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>轻小说文库</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 800px;
         margin: 0 auto; padding: 40px 20px; background: #0f1724; color: #e6eef8; }}
  h1 {{ font-size: 1.8em; margin-bottom: 8px; }}
  .subtitle {{ color: #94a3b8; margin-bottom: 32px; }}
  ul {{ list-style: none; padding: 0; }}
  li {{ margin: 12px 0; }}
  a {{ display: block; padding: 16px 20px; background: rgba(255,255,255,0.03);
      border: 1px solid rgba(255,255,255,0.06); border-radius: 8px;
      color: #e6eef8; text-decoration: none; font-size: 1.1em;
      transition: background 0.2s, border-color 0.2s; }}
  a:hover {{ background: rgba(96,165,250,0.1); border-color: #60a5fa; }}
  .book-id {{ font-size: 0.75em; color: #94a3b8; margin-left: 8px; }}
  .author {{ display: block; font-size: 0.8em; color: #60a5fa; margin-top: 4px; }}
  .counts {{ display: block; font-size: 0.75em; color: #64748b; margin-top: 2px; }}
  .desc {{ font-size: 0.85em; color: #94a3b8; margin: 8px 0 0 0; }}
</style>
</head>
<body>
<h1>📚 轻小说文库</h1>
<p class="subtitle">共 {len(book_ids)} 部作品</p>
<ul>
{''.join(entries)}
</ul>
<div style="text-align:center;color:#94a3b8;font-size:13px;margin-top:48px">
  由 Parallel Text Viewer 构建输出
</div>
</body>
</html>"""

    index_path = deploy_dir / "index.html"
    index_path.write_text(index_html, encoding="utf-8")
    logger.info(f"  ✓ 主索引页: {index_path}")
    return index_path


# ──────────────────────────────────────────────
#  打包
# ──────────────────────────────────────────────


def create_deploy_package(deploy_dir: Path, output_path: Path) -> Path:
    """将部署目录打包为 tar.gz"""
    output_path = Path(output_path)
    logger.info(f"打包中: {deploy_dir} → {output_path}")

    with tarfile.open(output_path, "w:gz") as tar:
        tar.add(deploy_dir, arcname=deploy_dir.name)

    size_mb = output_path.stat().st_size / 1024 / 1024
    logger.info(f"  ✓ 打包完成: {output_path} ({size_mb:.1f} MB)")
    return output_path


# ──────────────────────────────────────────────
#  推送到服务器
# ──────────────────────────────────────────────


def push_to_server(
    local_package: Path,
    remote_host: str = "elysia@ssh.loveelysia.org",
    remote_path: str = "/tmp/novels-deploy.tar.gz",
):
    """通过 SCP 推送部署包到服务器"""
    logger.info(f"推送至服务器: {remote_host}:{remote_path}")
    cmd = ["scp", str(local_package), f"{remote_host}:{remote_path}"]
    logger.info(f"  执行: {' '.join(cmd)}")
    logger.info("  请在终端中输入密码...")
    result = subprocess.run(cmd, shell=False)
    if result.returncode == 0:
        logger.info("  ✓ 文件传输成功")
    else:
        logger.error(f"  ✗ SCP 失败 (exit={result.returncode})")
        return False
    return True


def print_server_instructions(deploy_dir_name: str, archive_name: str):
    """打印服务器端操作指南"""
    print()
    print("=" * 60)
    print("  📋 服务器端操作步骤")
    print("=" * 60)
    print(f"""
  # 1. 解压部署包
  ssh elysia@ssh.loveelysia.org
  su
  cd /opt/docker
  tar -xzf /tmp/{archive_name}

  # 2. 如有旧版本需要清理
  rm -rf /opt/docker/ranobe/output

  # 3. 移动部署目录到目标位置（或创建 symlink）
  #    方式 A: 直接移动
  mv {deploy_dir_name} novels

  #    方式 B: 保留原 ranobe/output 软链接（推荐）
  #    rm -rf /opt/docker/ranobe/output
  #    ln -s /opt/docker/novels /opt/docker/ranobe/output

  # 4. 重启 Caddy 使新内容生效
  cd /opt/docker/caddy
  docker compose restart
  #    或: docker compose exec caddy caddy reload

  # 5. （可选）清理服务器上冗余的仓库克隆
  rm -rf /opt/docker/ranobe/{{data,parallel_text_viewer,.git,venv,scripts,demo,demo_output,examples,test_output,tests,.pytest_cache,parallel_text_viewer.egg-info,README.md,pyproject.toml,setup.py,LICENSE,API_REFERENCE.md,CLEANUP_PLAN.md,COMPLETION_SUMMARY.md,FINAL_STATUS_REPORT.md,naming_rule_demo_2930.json,.gitignore,.gitattributes}}
  #     保留: output/ docs/
""")
    print("=" * 60)


# ──────────────────────────────────────────────
#  Main
# ──────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(
        description="并行文本查看器 — 部署打包工具",
        epilog="""
  示例：
    python scripts/deploy.py
    python scripts/deploy.py --books 2580
    python scripts/deploy.py --push
    python scripts/deploy.py --push --host user@host --to /opt/docker/novels
    python scripts/deploy.py --no-images --deploy-dir /tmp/deploy
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--data-root", default="data", help="数据根目录（默认 data）")
    parser.add_argument("--deploy-dir", default="deploy", help="部署目录（默认 deploy）")
    parser.add_argument("--books", type=str, nargs="+", help="要构建的 book_id（默认自动发现所有）")
    parser.add_argument("--no-images", action="store_true", help="跳过图片复制")
    parser.add_argument(
        "--output-package",
        default=None,
        help="打包输出路径（默认 {deploy_dir}.tar.gz）",
    )
    parser.add_argument("--push", action="store_true", help="打包后推送到服务器")
    parser.add_argument(
        "--host",
        default="elysia@ssh.loveelysia.org",
        help="SSH 主机（默认 elysia@ssh.loveelysia.org）",
    )
    parser.add_argument(
        "--remote-path",
        default="/tmp/novels-deploy.tar.gz",
        help="服务器临时路径（默认 /tmp/novels-deploy.tar.gz）",
    )
    parser.add_argument("--clean", action="store_true", help="构建前清理旧的部署目录")
    args = parser.parse_args()

    # 切换到项目根目录
    project_root = Path(__file__).resolve().parents[1]
    try:
        os.chdir(project_root)
    except Exception:
        pass

    data_root = Path(args.data_root)
    if not data_root.is_absolute():
        data_root = project_root / data_root

    deploy_dir = Path(args.deploy_dir)
    if not deploy_dir.is_absolute():
        deploy_dir = project_root / deploy_dir

    # 发现作品
    if args.books:
        book_ids = args.books
    else:
        book_ids = discover_books(data_root)

    if not book_ids:
        logger.error(f"在 {data_root} 中未发现任何作品！")
        return 1

    logger.info(f"发现 {len(book_ids)} 部作品: {', '.join(book_ids)}")

    # 清理旧的部署目录
    if args.clean and deploy_dir.exists():
        logger.info(f"清理旧的部署目录: {deploy_dir}")
        shutil.rmtree(deploy_dir)

    # 逐部构建
    success_count = 0
    for book_id in book_ids:
        book_output = deploy_dir / book_id
        logger.info(f"── {book_id} ──")
        if build_book(data_root, book_id, book_output, copy_images=not args.no_images):
            success_count += 1

    if success_count == 0:
        logger.error("所有作品构建失败！")
        return 1

    # 生成主索引
    generate_master_index(deploy_dir, book_ids, data_root)

    logger.info(f"部署目录: {deploy_dir} ({success_count}/{len(book_ids)} 部成功)")

    # 打包
    archive_name = f"{deploy_dir.name}.tar.gz"
    output_package = (
        Path(args.output_package) if args.output_package else (project_root / archive_name)
    )
    create_deploy_package(deploy_dir, output_package)

    # 推送到服务器
    if args.push:
        push_to_server(output_package, args.host, args.remote_path)
        print_server_instructions(deploy_dir.name, archive_name)
    else:
        print()
        print(f"  部署包已就绪: {output_package}")
        print(f"  使用 --push 参数可自动推送到服务器。")

    return 0


if __name__ == "__main__":
    sys.exit(main())
