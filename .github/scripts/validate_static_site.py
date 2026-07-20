#!/usr/bin/env python3
"""결담 스페이스 정적 사이트의 필수 구성과 안전성을 검사한다."""

from __future__ import annotations

import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUBLIC_URL = "https://ssangkalweb.github.io/ssangkal-interior-demo/"
CONTACT_EMAIL = "vmvm87452154@gmail.com"
REQUIRED_FILES = (
    "AGENTS.md", "README.md", "index.html", "style.css", "script.js",
    "favicon.svg", "sitemap.xml", "404.html", ".nojekyll", ".gitignore",
    ".github/workflows/quality-checks.yml",
    ".github/scripts/validate_static_site.py",
)
TEXT_EXTENSIONS = {".md", ".html", ".css", ".js", ".svg", ".xml", ".yml", ".py"}
HIDDEN_CHARACTERS = ("\ufeff", "\u200b", "\u200c", "\u200d", "\u2060", "\u00ad")


class SiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.in_title = False
        self.metas: list[dict[str, str]] = []
        self.links: list[dict[str, str]] = []
        self.scripts: list[dict[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value or "" for key, value in attrs}
        if tag == "title":
            self.in_title = True
        elif tag == "meta":
            self.metas.append(values)
        elif tag == "link":
            self.links.append(values)
        elif tag == "script":
            self.scripts.append(values)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title and not self.title:
            self.title += data


failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        print(f"[PASS] {name}")
    else:
        message = f"[FAIL] {name}"
        if detail:
            message += f": {detail}"
        print(message)
        failures.append(message)


def read_utf8(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as error:
        failures.append(f"[FAIL] UTF-8 읽기: {path.relative_to(ROOT)} ({error})")
        return None


def meta_value(parser: SiteParser, key: str, value: str) -> str | None:
    for meta in parser.metas:
        if meta.get(key) == value:
            return meta.get("content")
    return None


def validate_required_files() -> None:
    missing = [name for name in REQUIRED_FILES if not (ROOT / name).is_file()]
    check("필수 파일 존재", not missing, ", ".join(missing))


def validate_encoding_and_hidden_characters() -> None:
    candidates = [path for path in ROOT.rglob("*") if path.is_file() and ".git" not in path.parts and (path.suffix.lower() in TEXT_EXTENSIONS or path.name in {".nojekyll", ".gitignore"})]
    bad_utf8: list[str] = []
    hidden: list[str] = []
    for path in candidates:
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            bad_utf8.append(str(path.relative_to(ROOT)))
            continue
        if any(character in content for character in HIDDEN_CHARACTERS):
            hidden.append(str(path.relative_to(ROOT)))
    check("모든 텍스트 파일 UTF-8", not bad_utf8, ", ".join(bad_utf8))
    check("숨은 문자 없음", not hidden, ", ".join(hidden))


def validate_html() -> None:
    source = read_utf8(ROOT / "index.html")
    if source is None:
        return
    parser = SiteParser()
    parser.feed(source)
    expected_title = "결담 스페이스 | 인테리어 홈페이지 포트폴리오 데모"
    description = "쌍칼 웹 스튜디오가 제작한 인테리어·리모델링업체 반응형 홈페이지 포트폴리오 데모입니다. 실제 인테리어 업체의 영업 사이트가 아닙니다."
    canonical = next((link.get("href") for link in parser.links if "canonical" in link.get("rel", "").split()), None)
    metadata_ok = (
        parser.title.strip() == expected_title
        and meta_value(parser, "name", "description") == description
        and meta_value(parser, "name", "robots") == "index, follow"
        and all(meta_value(parser, "property", name) for name in ("og:title", "og:description", "og:type", "og:url", "og:locale", "og:site_name"))
        and all(meta_value(parser, "name", name) for name in ("twitter:card", "twitter:title", "twitter:description"))
        and meta_value(parser, "property", "og:type") == "website"
        and meta_value(parser, "property", "og:locale") == "ko_KR"
        and meta_value(parser, "property", "og:site_name") == "쌍칼 웹 스튜디오"
        and not meta_value(parser, "property", "og:image")
    )
    check("HTML 메타데이터", metadata_ok)
    check("canonical 공개 URL", canonical == PUBLIC_URL, str(canonical))
    check("실제 문의 이메일", CONTACT_EMAIL in source)

    mailtos = re.findall(r'href=["\'](mailto:[^"\']+)["\']', source, flags=re.IGNORECASE)
    decoded_mailtos = [urllib.parse.unquote(item.replace("&amp;", "&")) for item in mailtos]
    required_fields = ("업체 또는 브랜드명:", "주요 작업 분야:", "홈페이지의 핵심 목적:", "연락 가능한 방법:")
    mailto_ok = any(
        item.startswith(f"mailto:{CONTACT_EMAIL}?")
        and "subject=[쌍칼 웹 스튜디오] 인테리어 홈페이지 제작 문의" in item
        and all(field in item for field in required_fields)
        for item in decoded_mailtos
    )
    check("한글 기본 양식 mailto 링크", mailto_ok)

    local_refs: list[str] = []
    for item in parser.links + parser.scripts:
        reference = item.get("href") or item.get("src")
        if not reference or reference.startswith(("http://", "https://", "mailto:", "#", "data:")):
            continue
        parsed_path = urllib.parse.urlparse(reference).path
        target = ROOT / parsed_path
        if parsed_path.startswith(("/", "\\")) or ".." in Path(parsed_path).parts or not target.is_file():
            local_refs.append(reference)
    check("잘못된 로컬 파일 경로 없음", not local_refs, ", ".join(local_refs))

    demo_phrases = (
        "실제 고객사가 아닌 연습용 샘플",
        "프로젝트와 서비스 내용은 화면 구성을 위한 예시",
        "실제 인테리어 업체의 영업 사이트가 아닙니다",
    )
    check("데모 고지 문구", all(phrase in source for phrase in demo_phrases))


def validate_xml() -> None:
    try:
        svg_root = ET.parse(ROOT / "favicon.svg").getroot()
        svg_ok = svg_root.tag.endswith("svg") and svg_root.attrib.get("viewBox") == "0 0 64 64"
    except (ET.ParseError, OSError):
        svg_ok = False
    check("SVG XML", svg_ok)

    try:
        sitemap_root = ET.parse(ROOT / "sitemap.xml").getroot()
        locations = [node.text for node in sitemap_root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        lastmods = sitemap_root.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}lastmod")
        sitemap_ok = locations == [PUBLIC_URL] and not lastmods
    except (ET.ParseError, OSError):
        sitemap_ok = False
    check("sitemap XML", sitemap_ok)


def validate_404() -> None:
    source = read_utf8(ROOT / "404.html") or ""
    check("404 복귀 주소", "페이지를 찾을 수 없습니다" in source and f'href="{PUBLIC_URL}"' in source)


def validate_secrets_and_placeholders() -> None:
    texts: list[str] = []
    for path in ROOT.rglob("*"):
        if path.is_file() and ".git" not in path.parts and (path.suffix.lower() in TEXT_EXTENSIONS or path.name in {".gitignore", ".nojekyll"}):
            content = read_utf8(path)
            if content is not None:
                texts.append(content)
    combined = "\n".join(texts)
    secret_patterns = (
        r"AKIA[0-9A-Z]{16}",
        r"gh[pousr]_[A-Za-z0-9]{20,}",
        r"sk-[A-Za-z0-9_-]{20,}",
        r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
        r"(?i)(?:api[_-]?key|password|auth[_-]?token)\s*[:=]\s*[\"'][^\"']{8,}[\"']",
    )
    found = [pattern for pattern in secret_patterns if re.search(pattern, combined)]
    check("비밀키 의심 문자열 없음", not found, ", ".join(found))
    example_domain = "example" + ".com"
    test_domain = "test" + ".com"
    fake_emails = (
        "example@" + example_domain,
        "hello@" + example_domain,
        "test@" + test_domain,
        "contact@" + example_domain,
    )
    check("기존 가짜 예시 이메일 없음", not any(email in combined.lower() for email in fake_emails))


def main() -> int:
    validate_required_files()
    validate_encoding_and_hidden_characters()
    validate_html()
    validate_xml()
    validate_404()
    validate_secrets_and_placeholders()
    if failures:
        print(f"\n[FAILURE] {len(failures)}개 검사를 확인해 주세요.")
        return 1
    print("\n[SUCCESS] 모든 정적 사이트 검사를 통과했습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
