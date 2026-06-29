# -*- coding: utf-8 -*-
"""Generate the Japanese report-meeting presentation (報告会用プレゼン資料).

Run:  python build_ppt.py   ->   docs/プレゼンテーション資料.pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from PIL import Image

BRAND = RGBColor(0xE8, 0x59, 0x0C)
BRAND_DARK = RGBColor(0xC2, 0x41, 0x0C)
DARK = RGBColor(0x1F, 0x29, 0x37)
GRAY = RGBColor(0x55, 0x5B, 0x66)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xFF, 0xF4, 0xED)
JP = "Yu Gothic"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


def _font(run, size, bold=False, color=DARK, font=JP):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = rPr.makeelement(qn("a:ea"), {})
        rPr.append(ea)
    ea.set("typeface", font)


def textbox(slide, l, t, w, h, anchor=None):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    if anchor:
        tf.vertical_anchor = anchor
    return tf


def rect(slide, l, t, w, h, color):
    sp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    sp.fill.solid()
    sp.fill.fore_color.rgb = color
    sp.line.fill.background()
    sp.shadow.inherit = False
    return sp


_page = [0]


def footer(slide):
    _page[0] += 1
    rect(slide, 0, SH - Inches(0.18), SW, Inches(0.18), BRAND)
    tf = textbox(slide, SW - Inches(1.2), SH - Inches(0.62), Inches(1.0), Inches(0.4))
    r = tf.paragraphs[0].add_run()
    r.text = str(_page[0])
    tf.paragraphs[0].alignment = PP_ALIGN.RIGHT
    _font(r, 11, color=GRAY)
    tf2 = textbox(slide, Inches(0.4), SH - Inches(0.62), Inches(6), Inches(0.4))
    r2 = tf2.paragraphs[0].add_run()
    r2.text = "Gourmet Reviews — 多言語飲食店口コミサイト"
    _font(r2, 10, color=GRAY)


def title_bar(slide, title):
    rect(slide, 0, 0, SW, Inches(1.1), BRAND)
    rect(slide, 0, Inches(1.1), SW, Inches(0.06), BRAND_DARK)
    tf = textbox(slide, Inches(0.5), Inches(0.18), SW - Inches(1), Inches(0.8),
                 anchor=MSO_ANCHOR.MIDDLE)
    r = tf.paragraphs[0].add_run()
    r.text = title
    _font(r, 28, bold=True, color=WHITE)


def add_bullets(tf, bullets, size=18, gap=6):
    first = True
    for item in bullets:
        level, text = item if isinstance(item, tuple) else (0, item)
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(gap)
        p.level = level
        marker = "•  " if level == 0 else "–  "
        r = p.add_run()
        r.text = marker + text
        _font(r, size - level * 2, color=DARK if level == 0 else GRAY)


def place_image(slide, path, l, t, max_w, max_h, border=True):
    iw, ih = Image.open(path).size
    ratio = min(max_w / iw, max_h / ih)
    w, h = int(iw * ratio), int(ih * ratio)
    left = l + (max_w - w) // 2
    pic = slide.shapes.add_picture(path, left, t, width=w, height=h)
    if border:
        pic.line.color.rgb = RGBColor(0xDD, 0xDD, 0xDD)
        pic.line.width = Pt(1)
    return pic


# ---- Slide builders --------------------------------------------------------
def slide_title():
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, SW, SH, BRAND)
    rect(s, 0, Inches(4.6), SW, Inches(0.08), WHITE)
    tf = textbox(s, Inches(1), Inches(2.0), SW - Inches(2), Inches(2.5))
    r = tf.paragraphs[0].add_run(); r.text = "🍽 Gourmet Reviews"
    _font(r, 44, bold=True, color=WHITE)
    p = tf.add_paragraph(); p.space_before = Pt(8)
    r = p.add_run(); r.text = "多言語対応 飲食店口コミサイト"
    _font(r, 28, bold=True, color=WHITE)
    tf2 = textbox(s, Inches(1), Inches(4.9), SW - Inches(2), Inches(2))
    for line, sz in [
        ("コワーク授業 補講課題 テーマ② 飲食店情報口コミサイト", 16),
        ("単位認定報告会 プレゼンテーション資料", 16),
        ("2026年6月　氏名：Bakhrom Safarov（学籍番号：＿＿＿＿）", 14),
    ]:
        pp = tf2.add_paragraph(); pp.space_after = Pt(4)
        rr = pp.add_run(); rr.text = line
        _font(rr, sz, color=WHITE)


def slide_section(num, title):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, SW, SH, LIGHT)
    rect(s, 0, Inches(3.0), Inches(0.3), Inches(1.5), BRAND)
    tf = textbox(s, Inches(0.8), Inches(3.0), SW - Inches(1.5), Inches(1.6),
                 anchor=MSO_ANCHOR.MIDDLE)
    r = tf.paragraphs[0].add_run(); r.text = f"{num}"
    _font(r, 20, bold=True, color=BRAND)
    p = tf.add_paragraph(); r = p.add_run(); r.text = title
    _font(r, 34, bold=True, color=DARK)
    footer(s)


def slide_bullets(title, bullets, size=18):
    s = prs.slides.add_slide(BLANK)
    title_bar(s, title)
    tf = textbox(s, Inches(0.7), Inches(1.5), SW - Inches(1.4), Inches(5.4))
    add_bullets(tf, bullets, size=size)
    footer(s)
    return s


def slide_image(title, path, caption=None, bullets=None):
    s = prs.slides.add_slide(BLANK)
    title_bar(s, title)
    if bullets:
        place_image(s, path, Inches(0.5), Inches(1.4), Inches(7.6), Inches(5.4))
        tf = textbox(s, Inches(8.4), Inches(1.6), Inches(4.6), Inches(5.0))
        add_bullets(tf, bullets, size=16, gap=8)
    else:
        place_image(s, path, Inches(0.5), Inches(1.4), Inches(12.3), Inches(5.2))
    if caption:
        tf = textbox(s, Inches(0.5), Inches(6.75), SW - Inches(1), Inches(0.4))
        r = tf.paragraphs[0].add_run(); r.text = caption
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        _font(r, 12, color=GRAY)
    footer(s)


def slide_images_row(title, items):
    """items: list of (path, label)."""
    s = prs.slides.add_slide(BLANK)
    title_bar(s, title)
    n = len(items)
    margin = Inches(0.4)
    gap = Inches(0.3)
    total_gap = gap * (n - 1) + margin * 2
    cell_w = (SW - total_gap) // n
    x = margin
    for path, label in items:
        place_image(s, path, x, Inches(1.5), cell_w, Inches(4.6))
        tf = textbox(s, x, Inches(6.2), cell_w, Inches(0.5))
        r = tf.paragraphs[0].add_run(); r.text = label
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        _font(r, 16, bold=True, color=BRAND_DARK)
        x += cell_w + gap
    footer(s)


def slide_table(title, header, rows, col_widths=None, size=12):
    s = prs.slides.add_slide(BLANK)
    title_bar(s, title)
    nrows, ncols = len(rows) + 1, len(header)
    left, top = Inches(0.6), Inches(1.5)
    width, height = SW - Inches(1.2), Inches(5.2)
    gt = s.shapes.add_table(nrows, ncols, left, top, width, height).table
    if col_widths:
        for j, w in enumerate(col_widths):
            gt.columns[j].width = Inches(w)
    for j, htext in enumerate(header):
        cell = gt.cell(0, j)
        cell.fill.solid(); cell.fill.fore_color.rgb = BRAND
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        para = cell.text_frame.paragraphs[0]
        r = para.add_run(); r.text = htext
        _font(r, size, bold=True, color=WHITE)
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = gt.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if i % 2 else LIGHT
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            para = cell.text_frame.paragraphs[0]
            r = para.add_run(); r.text = str(val)
            _font(r, size - 1, color=DARK)
    footer(s)


# ============================ BUILD =========================================
slide_title()

slide_bullets("目次", [
    "1. 背景・目的",
    "2. ターゲットと解決する課題",
    "3. サービス概要・必須機能",
    "4. デモンストレーション（一覧・検索／詳細・地図・口コミ）",
    "5. 多言語対応（日・ウズベク・露・英）",
    "6. 使用技術・システム構成・DB設計",
    "7. 工夫した点・テスト結果",
    "8. 今後の課題・まとめ",
], size=20)

slide_section("01", "背景・目的")
slide_bullets("背景・目的", [
    "ウズベキスタンには多様な飲食店があるが、複数言語で口コミを共有できるサービスが少ない",
    "ウズベク語・ロシア語・日本語・英語が混在し、言語の壁で情報が共有されにくい",
    (1, "→ 4言語対応の飲食店口コミサイトを構築する"),
    "利用者が母語で店舗を検索し、評価・口コミ・写真・地図情報を共有できる",
    "飲食店オーナーは店舗情報を発信できる",
])

slide_section("02", "ターゲットと解決する課題")
slide_bullets("ターゲットユーザー・解決する課題", [
    "■ ターゲットユーザー",
    (1, "ウズベキスタン在住の多言語利用者（ウズベク語／ロシア語）"),
    (1, "在住・訪問する外国人（日本人・英語話者など）"),
    (1, "店舗情報を発信したい飲食店オーナー"),
    "■ 解決する課題",
    (1, "多言語で共通して使えるレビューサービスの不足"),
    (1, "場所・評価・写真をまとめて確認できる場所がない"),
    (1, "気軽に口コミを投稿・編集できる仕組みが必要"),
])

slide_section("03", "サービス概要・必須機能")
slide_table("必須機能一覧（仕様の9項目をすべて実装）",
    ["#", "機能", "概要"],
    [
        ["1", "店舗の登録・編集・削除", "会員が店舗を登録／本人・管理者が編集・削除"],
        ["2", "口コミの登録・編集", "星評価＋コメント＋写真を投稿・編集"],
        ["3", "他者の口コミ閲覧", "詳細ページで全口コミを一覧表示"],
        ["4", "多言語対応", "ウズベク・英・露・日の4言語切替"],
        ["5", "基礎情報＋口コミ＋画像＋地図", "写真投稿と地図表示（緯度経度）"],
        ["6", "管理者機能", "管理画面から全データを管理"],
        ["7", "利用者登録", "登録・ログイン・ログアウト"],
        ["8", "店舗検索", "検索・カテゴリ絞り込み・並び替え"],
        ["9", "使いやすいデザイン", "Bootstrap 5でレスポンシブなUI"],
    ],
    col_widths=[0.7, 3.6, 7.8], size=12)

slide_section("04", "デモンストレーション")
slide_image("デモ① 店舗一覧・検索・絞り込み", "/tmp/shot_home_ja.png",
    bullets=[
        "店舗をカード形式で一覧表示",
        "店名・住所・キーワードで検索",
        "カテゴリで絞り込み",
        "新着順／評価順／口コミ数で並び替え",
        "各カードに平均評価・星・口コミ数を表示",
    ])
slide_image("デモ② 店舗詳細・地図・口コミ", "/tmp/shot_detail_ja.png",
    bullets=[
        "基礎情報・平均評価・価格帯を表示",
        "Leaflet＋OpenStreetMapで位置を表示",
        "他の利用者の口コミを一覧表示",
        "ログインユーザーは口コミを投稿・編集",
        "登録者・管理者のみ編集／削除が可能",
    ])
slide_image("デモ③ 会員登録", "/tmp/shot_signup_ja.png",
    bullets=[
        "ユーザー名・メール・パスワードで登録",
        "Django標準の認証を利用",
        "パスワードはハッシュ化して保存",
        "登録後は自動的にログイン",
    ])

slide_section("05", "多言語対応")
slide_images_row("4言語対応（同じ画面の言語切替）", [
    ("/tmp/shot_home_ja.png", "日本語"),
    ("/tmp/shot_home_ru.png", "ロシア語"),
    ("/tmp/shot_home_uz.png", "ウズベク語"),
])
slide_bullets("多言語対応の仕組み", [
    "Django i18n（gettext）で画面文言を国際化",
    "翻訳カタログ（.po）を日・ウズベク・露で整備し .mo にコンパイル",
    "LocaleMiddlewareでセッション／Cookie／Accept-Languageから言語を判定",
    "画面右上の言語切替で4言語を即時に変更",
    (1, "96件以上の文言を各言語で翻訳"),
])

slide_section("06", "技術・構成・DB設計")
slide_table("使用技術",
    ["分類", "技術", "選定理由"],
    [
        ["言語", "Python 3.9", "学習コストが低く実績が豊富"],
        ["FW", "Django 4.2 LTS", "認証・管理画面・i18nを標準搭載"],
        ["DB", "SQLite", "設定不要・移行も容易"],
        ["フロント", "Bootstrap 5", "短期間で整ったUIを実現"],
        ["地図", "Leaflet + OpenStreetMap", "APIキー不要・無料"],
    ],
    col_widths=[1.8, 4.0, 6.3], size=13)
slide_bullets("システム構成（MTVアーキテクチャ）", [
    "ブラウザ → Django（View）→ Model（ORM）→ SQLite",
    "View がデータを取得し Template でHTMLを生成して返す",
    "地図はブラウザ上でLeafletがOpenStreetMapタイルを読み込む",
    "画像は Pillow + Django ImageField で保存・表示",
])
slide_table("データベース設計（主なテーブル）",
    ["テーブル", "主な項目", "関連"],
    [
        ["Category", "name, slug, icon", "1 — * Restaurant"],
        ["Restaurant", "name, address, 緯度経度, 価格帯, main_image", "* — 1 Category"],
        ["RestaurantImage", "restaurant, image, caption", "* — 1 Restaurant"],
        ["Review", "restaurant, user, rating, comment, image", "* — 1 Restaurant / User"],
        ["User", "username, email, password(ハッシュ)", "Django標準"],
    ],
    col_widths=[2.4, 6.4, 3.3], size=12)

slide_section("07", "工夫した点・テスト結果")
slide_bullets("工夫した点・苦労した点", [
    "■ 工夫した点",
    (1, "Djangoの管理画面・認証・i18nを活用し短期間で実装"),
    (1, "地図クリックで緯度経度を設定できる入力UI"),
    (1, "無料のLeaflet＋OpenStreetMapでコストゼロの地図表示"),
    "■ 苦労した点と解決",
    (1, "4言語の翻訳整備 → gettextで96件以上を国際化"),
    (1, "重複口コミ防止 → (店舗,ユーザー)のユニーク制約"),
])
slide_table("テスト結果（16項目 全件合格）",
    ["No", "テスト項目", "結果"],
    [
        ["T-01〜02", "画面表示（一覧・詳細）", "合格"],
        ["T-03〜04", "会員登録・ログイン", "合格"],
        ["T-05〜06", "店舗登録・口コミ投稿", "合格"],
        ["T-07〜09", "検索・絞り込み・並び替え", "合格"],
        ["T-10〜13", "多言語切替（日・ウズ・露・英）", "合格"],
        ["T-14〜16", "地図表示・権限制御・管理機能", "合格"],
    ],
    col_widths=[2.2, 7.6, 2.3], size=13)

slide_section("08", "今後の課題・まとめ")
slide_bullets("今後の課題", [
    "本番環境へのデプロイ（PostgreSQL・クラウド）",
    "店舗情報そのものの多言語登録（現状はUIの多言語化が中心）",
    "口コミへのコメント・いいね、画像の複数枚投稿",
    "AIによる口コミ要約・不適切投稿の自動検出",
])
slide_bullets("まとめ", [
    "テーマ②「飲食店情報口コミサイト」をDjangoで開発",
    "必須機能9項目をすべて実装し、16件のテストに全件合格",
    "多言語・地図・画像・認証・管理など実務的な機能を経験",
    "要件定義〜設計〜実装〜テスト〜発表の一連の工程を完遂",
], size=20)

# closing
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, SW, SH, BRAND)
tf = textbox(s, Inches(1), Inches(3.0), SW - Inches(2), Inches(1.5),
             anchor=MSO_ANCHOR.MIDDLE)
r = tf.paragraphs[0].add_run(); r.text = "ご清聴ありがとうございました"
tf.paragraphs[0].alignment = PP_ALIGN.CENTER
_font(r, 36, bold=True, color=WHITE)

prs.save("docs/プレゼンテーション資料.pptx")
print(f"Saved docs/プレゼンテーション資料.pptx  ({len(prs.slides._sldIdLst)} slides)")
