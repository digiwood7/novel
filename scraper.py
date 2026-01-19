# scraper.py - 노벨피아 랭킹 크롤러
from playwright.sync_api import sync_playwright
# from supabase import create_client
import os
import re
import json
from datetime import datetime
from pathlib import Path

def extract_novel_id(onclick_attr):
    """onclick 속성에서 노벨 ID 추출"""
    match = re.search(r'/novel/(\d+)', onclick_attr)
    return match.group(1) if match else None

def parse_view_count(view_str):
    """조회수 문자열을 숫자로 변환 (1.4K -> 1400)"""
    view_str = view_str.strip()
    if 'K' in view_str:
        return int(float(view_str.replace('K', '')) * 1000)
    elif 'M' in view_str:
        return int(float(view_str.replace('M', '')) * 1000000)
    else:
        return int(view_str)

def save_data(novels, filename="novel_rankings.json"):
    """크롤링된 데이터를 JSON으로 저장"""
    today = datetime.now().strftime("%Y-%m-%d")
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)

    filepath = data_dir / filename

    # 기존 데이터 로드
    if filepath.exists():
        with open(filepath, 'r', encoding='utf-8') as f:
            existing_data = json.load(f)
    else:
        existing_data = {}

    # 오늘 날짜 데이터 저장
    existing_data[today] = novels

    # JSON 저장
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(existing_data, f, ensure_ascii=False, indent=2)

    print(f"[*] Data saved to {filepath}")
    return filepath

def load_data(filename="novel_rankings.json"):
    """저장된 JSON 데이터 로드"""
    filepath = Path("data") / filename
    if filepath.exists():
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def run():
    url = "https://novelpia.com/top100/freestory/today/view/all/new?main_genre="

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print(f"[*] 접속 중: {url}")
        page.goto(url)
        page.wait_for_selector(".col-md-2.novelbox")

        # 모든 작품 컨테이너 선택
        items = page.query_selector_all(".col-md-2.novelbox.mobile_hidden")
        print(f"[+] {len(items)}개의 작품 발견\n")

        novels = []
        for idx, item in enumerate(items, 1):
            try:
                # 1. 노벨 ID 추출
                onclick = item.get_attribute("onclick") or ""
                novel_id = extract_novel_id(onclick)

                if not novel_id:
                    div_onclick = item.query_selector("div[onclick]")
                    if div_onclick:
                        onclick = div_onclick.get_attribute("onclick") or ""
                        novel_id = extract_novel_id(onclick)

                # 2. 제목 추출
                title_elem = item.query_selector("b.cut_line_one")
                title = title_elem.text_content().strip() if title_elem else "N/A"

                # 3. 현재 순위 추출
                rank_elem = item.query_selector("div.thumb_s1")
                ranking = rank_elem.text_content().strip() if rank_elem else "N/A"

                # 4. 조회수 추출
                view_elem = item.query_selector("div.thumb_s5 font.thumb_s4")
                view_text = view_elem.text_content() if view_elem else "0"
                # 아이콘 텍스트 제거
                view_count_str = ''.join(c for c in view_text if c.isdigit() or c in '.KM')
                view_count = parse_view_count(view_count_str) if view_count_str else 0

                novel_data = {
                    "id": novel_id,
                    "title": title,
                    "ranking": ranking,
                    "view_count": view_count,
                    "view_count_display": view_count_str
                }
                novels.append(novel_data)

                print(f"[{ranking}] ID: {novel_id} | {title} | gohwasu: {view_count_str}")

            except Exception as e:
                print(f"[-] hanmok {idx} parsing silpae: {str(e)}")

        browser.close()

        # 결과 출력
        print(f"\n{'='*80}")
        print(f"[DONE] Total {len(novels)} novels collected")

        # 데이터 저장
        save_data(novels)

        if novels:
            print(f"First: {novels[0]}")
            print(f"Last: {novels[-1]}")

        return novels

if __name__ == "__main__":
    run()
