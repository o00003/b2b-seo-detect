#!/usr/bin/env python3
"""
extract_research.py - 从 foreign-trade-industry-researcher 调研报告中提取关键数据
供 b2b-seo-detect 技能使用

用法：
  python3 extract_research.py <调研报告文件夹路径>
  python3 extract_research.py "D:/外贸市场调研库长期更新/01-行业调研/东南亚电力电缆行业-Industry-Landscape"
  python3 extract_research.py <路径> --json   # 仅输出 JSON 文件路径
"""

import sys
import os
import re
import json
from pathlib import Path


# ─────────────────────────────────────
# 工具函数
# ─────────────────────────────────────

def safe_print(*args, **kwargs):
    """安全打印，自动处理 Windows GBK 编码问题"""
    try:
        print(*args, **kwargs)
    except UnicodeEncodeError:
        msg = " ".join(str(a) for a in args)
        print(msg.encode("gbk", errors="replace").decode("gbk"), **kwargs)


def read_file(folder: Path, filename: str) -> str:
    """读取调研报告中的单个 MD 文件"""
    path = folder / filename
    if not path.exists():
        return ""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


def extract_frontmatter(text: str) -> dict:
    """用正则提取 YAML frontmatter（无 yaml 依赖）"""
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not match:
        return {}
    result = {}
    for line in match.group(1).split("\n"):
        if ":" in line:
            key, _, val = line.partition(":")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            result[key] = val
    return result


def get_section_lines(text: str, heading_re: str):
    """
    提取某个 ### 小节的所有行（不含标题行，不含下一个 ### 行）
    heading_re: 正则，匹配标题行，如 r"###\s*1" 或 r"本地语言搜索词"
    返回：list of str（行内容，已 strip）
    """
    lines = text.split("\n")
    in_section = False
    section_lines = []
    for line in lines:
        stripped = line.strip()
        if not in_section:
            if re.search(heading_re, stripped):
                in_section = True
                continue  # 跳过标题行本身
        else:
            if stripped.startswith("###"):
                break
            section_lines.append(stripped)
    return section_lines


def parse_md_table(lines):
    """
    从文本行中解析 Markdown 表格，返回 list of dict（每行一个 dict，key 为表头）
    自动跳过 --- 分隔行
    """
    header = None
    rows = []
    for line in lines:
        if not line.startswith("|"):
            continue
        # 去掉首尾的 |，然后按 | 分割
        content = line.strip()
        if content.endswith("|"):
            content = content[:-1]
        if content.startswith("|"):
            content = content[1:]
        cols = [c.strip() for c in content.split("|")]
        # 检查是否是 --- 分隔行
        if all(re.match(r"^-+$", c.strip()) for c in cols if c.strip()):
            continue
        # 表头行
        if header is None:
            header = cols
        else:
            # 数据行：补齐长度
            while len(cols) < len(header):
                cols.append("")
            row = {}
            for i, h in enumerate(header):
                row[h] = cols[i] if i < len(cols) else ""
            rows.append(row)
    return rows


# ─────────────────────────────────────
# 提取函数
# ─────────────────────────────────────

def extract_keywords(text: str) -> dict:
    """
    从 07-关键词与买家搜索习惯.md 提取关键词
    返回：{"local": [], "b2b": [], "habits": [], "confidence": "low"|"medium"|"high"}
    """
    result = {"local": [], "b2b": [], "habits": [], "confidence": "low"}

    if not text:
        return result

    # 1. 本地语言搜索词（### 1 小节）
    lines_1 = get_section_lines(text, r"###\s*1")
    tables_1 = parse_md_table(lines_1)
    for row in tables_1:
        # 表头可能是：搜索词、翻译、搜索频率、证据
        kw = ""
        for key in row:
            if "搜索词" in key or "关键词" in key:
                kw = row[key].strip()
                break
        if not kw and len(row) >= 1:
            kw = list(row.values())[0].strip()
        if kw and kw not in ["", "搜索词", "关键词"] and kw not in result["local"]:
            result["local"].append(kw)

    # 2. B2B 平台搜索词（### 3 小节）
    lines_3 = get_section_lines(text, r"###\s*3")
    tables_3 = parse_md_table(lines_3)
    for row in tables_3:
        kw = ""
        for key in row:
            if "搜索词" in key or "关键词" in key:
                kw = row[key].strip()
                break
        if not kw and len(row) >= 1:
            kw = list(row.values())[0].strip()
        if kw and kw not in ["", "搜索词", "关键词"] and kw not in result["b2b"]:
            result["b2b"].append(kw)

    # 3. 买家搜索习惯（### 4 小节，提取列表项）
    lines_4 = get_section_lines(text, r"###\s*4")
    for line in lines_4:
        if line and not line.startswith("#") and not line.startswith("|"):
            # 去掉列表标记
            cleaned = re.sub(r"^\s*[-*]\s*", "", line).strip()
            if cleaned and cleaned not in result["habits"]:
                result["habits"].append(cleaned)

    # 置信度
    if "数据严重不足" in text or "待验证" in text:
        result["confidence"] = "low"
    elif "已识别" in text and "待验证" not in text:
        result["confidence"] = "medium"
    else:
        result["confidence"] = "low"

    return result


def extract_competitors(text: str) -> dict:
    """
    从 04-品牌与竞品数据库.md 提取竞品信息
    返回：{"brands": [{"name", "company", "country", ...}], "confidence": ...}
    """
    result = {"brands": [], "confidence": "low"}

    if not text:
        return result

    lines = text.split("\n")
    current_country = ""
    in_table = False
    header = None

    for i, line in enumerate(lines):
        stripped = line.strip()

        # 检测国家/地区章节标题（### X. 国家市场品牌）
        country_match = re.match(r"###\s*\d+\..*?市场品牌", stripped)
        if country_match:
            current_country = re.sub(r"###\s*\d+\.", "", stripped).replace("市场品牌", "").strip()
            continue

        # 检测表格行
        if stripped.startswith("|"):
            # 解析表格行
            content = stripped
            if content.endswith("|"):
                content = content[:-1]
            if content.startswith("|"):
                content = content[1:]
            cols = [c.strip() for c in content.split("|")]

            # 检查是否是 --- 分隔行
            if all(re.match(r"^-+$", c.strip()) for c in cols if c.strip()):
                continue

            # 表头行
            if header is None:
                header = cols
                continue

            # 数据行
            row = {}
            for j, h in enumerate(header):
                row[h] = cols[j] if j < len(cols) else ""

            brand_name = row.get("品牌", "").strip()
            if brand_name and brand_name not in ["品牌", ""]:
                if not any(b["name"] == brand_name for b in result["brands"]):
                    result["brands"].append({
                        "name": brand_name,
                        "company": row.get("公司名", "").strip(),
                        "url": "",
                        "country": current_country,
                        "price_band": row.get("价格带", "").strip(),
                        "certifications": row.get("认证", "").strip(),
                    })
        else:
            # 非表格行，重置 header
            if stripped and not stripped.startswith("#"):
                header = None

    # 置信度
    if "数据严重不足" in text:
        result["confidence"] = "low"
    elif "已识别品牌" in text:
        result["confidence"] = "medium"
    else:
        result["confidence"] = "low"

    return result


def extract_painpoints(text: str) -> dict:
    """
    从 03-应用场景与用户痛点.md 提取用户痛点
    返回：{"scenes": [{"scene", "products", "painpoints": []}], "quotes": [], "confidence": ...}
    """
    result = {"scenes": [], "quotes": [], "confidence": "low"}

    if not text:
        return result

    lines = text.split("\n")
    current_scene = None

    for line in lines:
        stripped = line.strip()

        # 检测场景标题（#### 场景X：名称）
        scene_match = re.match(r"####\s*场景\d+\s*[:：]\s*(.+)", stripped)
        if scene_match:
            if current_scene:
                result["scenes"].append(current_scene)
            current_scene = {
                "scene": scene_match.group(1).strip(),
                "products": "",
                "painpoints": []
            }
            continue

        # 提取产品信息
        if current_scene and stripped.startswith("- **产品**"):
            val = stripped.split("：", 1)[-1].strip() if "：" in stripped else ""
            current_scene["products"] = val
            continue

        # 提取痛点列表
        if current_scene and stripped.startswith("- **痛点**"):
            val = stripped.split("：", 1)[-1].strip() if "：" in stripped else ""
            if val and val not in current_scene["painpoints"]:
                current_scene["painpoints"].append(val)
            continue

        # 提取用户原话（引用块）
        quote_match = re.match(r"^\s*>+\s*[\"「]?(.*?)[\"」]?\s*$", stripped)
        if quote_match:
            q = quote_match.group(1).strip()
            if q and q not in result["quotes"]:
                result["quotes"].append(q)

    if current_scene:
        result["scenes"].append(current_scene)

    # 置信度
    if "数据不足" in text or "待验证" in text:
        result["confidence"] = "low"
    elif len(result["quotes"]) > 0:
        result["confidence"] = "high"
    else:
        result["confidence"] = "medium"

    return result


def extract_certifications(text: str) -> dict:
    """
    从 10-认证关税合规.md 提取认证信息
    返回：{"mandatory": [{country, cert, agency}], "voluntary": [...], ...}
    """
    result = {
        "mandatory": [],
        "voluntary": [],
        "hs_codes": [],
        "ftas": [],
        "confidence": "medium"
    }

    if not text:
        return result

    # 强制认证（### 强制认证 小节）
    lines_m = get_section_lines(text, r"###\s*强制认证")
    tables_m = parse_md_table(lines_m)
    for row in tables_m:
        country = ""
        cert = ""
        for key in row:
            if "国家" in key or "国别" in key:
                country = row[key].strip()
            if "认证" in key or "强制" in key:
                cert = row[key].strip()
        if country and country not in ["", "国家"] and not any(c["country"] == country and c["cert"] == cert for c in result["mandatory"]):
            result["mandatory"].append({
                "country": country,
                "cert": cert,
                "agency": row.get("认证机构", row.get("机构", "")).strip(),
                "standard": row.get("标准依据", row.get("标准", "")).strip(),
            })

    # 自愿性认证（### 自愿性认证 小节）
    lines_v = get_section_lines(text, r"###\s*自愿性")
    tables_v = parse_md_table(lines_v)
    for row in tables_v:
        cert = list(row.values())[0].strip() if row else ""
        if cert and cert not in ["", "认证"] and not any(c["cert"] == cert for c in result["voluntary"]):
            result["voluntary"].append({
                "cert": cert,
                "scope": row.get("适用范围", row.get("范围", "")).strip(),
                "value": row.get("价值", row.get("加分项", "")).strip(),
            })

    return result


# ─────────────────────────────────────
# 主流程
# ─────────────────────────────────────

def extract_all(research_folder: str) -> dict:
    """提取调研报告所有关键数据，输出 JSON"""
    folder = Path(research_folder)
    if not folder.exists():
        return {"error": f"文件夹不存在: {research_folder}"}

    # 读取 frontmatter（从任意文件）
    frontmatter = {}
    for md_file in folder.glob("*.md"):
        text = read_file(folder, md_file.name)
        frontmatter = extract_frontmatter(text)
        if frontmatter:
            break

    result = {
        "source": str(folder.resolve()),
        "industry": frontmatter.get("industry", ""),
        "market": frontmatter.get("market", ""),
        "research_date": frontmatter.get("research_date", ""),
        "confidence": frontmatter.get("confidence", "low"),
        "keywords": {},
        "competitors": {},
        "painpoints": {},
        "certifications": {},
    }

    # 07 - 关键词
    text_07 = read_file(folder, "07-关键词与买家搜索习惯.md")
    if text_07:
        result["keywords"] = extract_keywords(text_07)

    # 04 - 竞品
    text_04 = read_file(folder, "04-品牌与竞品数据库.md")
    if text_04:
        result["competitors"] = extract_competitors(text_04)

    # 03 - 痛点
    text_03 = read_file(folder, "03-应用场景与用户痛点.md")
    if text_03:
        result["painpoints"] = extract_painpoints(text_03)

    # 10 - 认证
    text_10 = read_file(folder, "10-认证关税合规.md")
    if text_10:
        result["certifications"] = extract_certifications(text_10)

    return result


def print_summary(data: dict):
    """打印提取结果摘要（给人看），同时写入 UTF-8 文件"""
    lines = []
    lines.append("=" * 60)
    lines.append("  调研报告数据提取结果")
    lines.append("=" * 60)
    lines.append(f"  来源：{data.get('source', '')}")
    lines.append(f"  行业：{data.get('industry', '')}  |  市场：{data.get('market', '')}")
    lines.append(f"  置信度：{data.get('confidence', 'low')}")
    lines.append("=" * 60)
    lines.append("")

    # 关键词
    kw = data.get("keywords", {})
    local_kws = kw.get("local", [])
    if local_kws:
        lines.append(f"【本地语言关键词】（{len(local_kws)} 个）")
        for w in local_kws[:10]:
            lines.append(f"  - {w}")
        if len(local_kws) > 10:
            lines.append(f"  ... 共 {len(local_kws)} 个")
    b2b_kws = kw.get("b2b", [])
    if b2b_kws:
        lines.append(f"\n【B2B 平台关键词】（{len(b2b_kws)} 个）")
        for w in b2b_kws[:10]:
            lines.append(f"  - {w}")
    lines.append("")

    # 竞品
    comp = data.get("competitors", {})
    brands = comp.get("brands", [])
    if brands:
        lines.append(f"【竞品品牌】（{len(brands)} 个）")
        for b in brands[:10]:
            name = b.get("name", "")
            country = b.get("country", "未知")
            price = b.get("price_band", "未知")
            lines.append(f"  - {name} ({country}) | 价格带：{price}")
        if len(brands) > 10:
            lines.append(f"  ... 共 {len(brands)} 个")
    lines.append("")

    # 痛点
    pp = data.get("painpoints", {})
    scenes = pp.get("scenes", [])
    if scenes:
        lines.append(f"【应用场景】（{len(scenes)} 个）")
        for s in scenes:
            lines.append(f"  - {s.get('scene', '')}")
            for p in s.get("painpoints", [])[:2]:
                lines.append(f"    痛点：{p}")
    quotes = pp.get("quotes", [])
    if quotes:
        lines.append(f"\n【用户原话】（{len(quotes)} 条）")
        for q in quotes[:5]:
            lines.append(f"  > {q}")
    lines.append("")

    # 认证
    cert = data.get("certifications", {})
    mandatory = cert.get("mandatory", [])
    if mandatory:
        lines.append(f"【强制认证】（{len(mandatory)} 项）")
        for c in mandatory:
            lines.append(f"  - {c.get('country', '')}：{c.get('cert', '')}")
    voluntary = cert.get("voluntary", [])
    if voluntary:
        lines.append(f"\n【自愿性认证】（{len(voluntary)} 项）")
        for c in voluntary:
            lines.append(f"  - {c.get('cert', '')}：{c.get('value', '')}")
    lines.append("")

    # 写入 UTF-8 文件
    output_file = Path("extract_research_output.txt")
    try:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        lines.append(f"\n[OK] 详细输出已保存到：{output_file.resolve()}")
    except Exception as e:
        lines.append(f"\n[WARN] 无法写入输出文件：{e}")

    # 控制台打印（用 safe_print 避免编码错误）
    for line in lines:
        safe_print(line)


def main():
    if len(sys.argv) < 2:
        safe_print(__doc__)
        sys.exit(1)

    research_folder = sys.argv[1]
    data = extract_all(research_folder)

    if "error" in data:
        safe_print(f"错误：{data['error']}")
        sys.exit(1)

    # 始终将 JSON 写入文件（UTF-8，无编码问题）
    output_json = Path("extract_research_output.json")
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    safe_print(f"\n[OK] JSON 数据已保存到：{output_json.resolve()}")

    # --json：仅输出 JSON 文件路径（不打印摘要）
    if "--json" in sys.argv:
        pass  # 静默模式，仅告知 JSON 路径
    else:
        # 打印摘要
        print_summary(data)


if __name__ == "__main__":
    main()
