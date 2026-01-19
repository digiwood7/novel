"""
HTML 대시보드 생성 스크립트
- 저장된 JSON 데이터를 읽어서 엑셀 같은 표 형태로 변환
- 1열: 작품 제목 및 ID
- 가로: 날짜별 조회수 추이
"""

import json
from pathlib import Path
from datetime import datetime

def load_data(filename="novel_rankings.json"):
    """저장된 JSON 데이터 로드"""
    filepath = Path("data") / filename
    if filepath.exists():
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def get_all_dates(data):
    """모든 날짜를 정렬된 순서로 반환"""
    return sorted(data.keys())

def merge_novels_by_id(data):
    """모든 날짜의 데이터를 노벨 ID 기준으로 병합"""
    novel_dict = {}

    for date, novels in data.items():
        for novel in novels:
            novel_id = novel['id']
            if novel_id not in novel_dict:
                novel_dict[novel_id] = {
                    'id': novel_id,
                    'title': novel['title'],
                    'ranking_by_date': {},
                    'view_count_by_date': {}
                }
            novel_dict[novel_id]['ranking_by_date'][date] = novel['ranking']
            novel_dict[novel_id]['view_count_by_date'][date] = novel['view_count']

    return novel_dict

def get_latest_view_count(novel_dict):
    """최신 조회수 기준으로 정렬"""
    novel_list = list(novel_dict.values())
    # 가장 최신 날짜의 조회수로 정렬
    novel_list.sort(key=lambda x: max(x['view_count_by_date'].values()), reverse=True)
    return novel_list

def format_number(num):
    """숫자를 K/M 포맷으로 변환"""
    if num >= 1000000:
        return f"{num / 1000000:.1f}M"
    elif num >= 1000:
        return f"{num / 1000:.1f}K"
    else:
        return str(num)

def generate_html(data):
    """HTML 표 생성"""
    dates = get_all_dates(data)
    novel_dict = merge_novels_by_id(data)
    sorted_novels = get_latest_view_count(novel_dict)

    if not dates:
        return "<p>No data available</p>"

    # HTML 시작
    html = """<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NovelPia Ranking Data</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #f5f5f5;
            padding: 20px;
        }

        .container {
            max-width: 100%;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }

        .header {
            margin-bottom: 30px;
        }

        .header h1 {
            font-size: 1.8em;
            color: #333;
            margin-bottom: 10px;
        }

        .header p {
            color: #666;
            font-size: 0.95em;
        }

        .table-wrapper {
            overflow-x: auto;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.9em;
        }

        thead {
            background: #2c3e50;
            color: white;
            sticky: top;
        }

        th {
            padding: 12px;
            text-align: left;
            font-weight: 600;
            border: 1px solid #34495e;
            min-width: 120px;
        }

        th:first-child {
            min-width: 300px;
            position: sticky;
            left: 0;
            background: #2c3e50;
            z-index: 10;
        }

        td {
            padding: 10px 12px;
            border: 1px solid #ddd;
            text-align: center;
            background: white;
        }

        td:first-child {
            text-align: left;
            background: #f9f9f9;
            position: sticky;
            left: 0;
            z-index: 5;
            font-weight: 500;
            font-size: 0.85em;
            line-height: 1.4;
        }

        tbody tr:nth-child(odd) td {
            background: #ffffff;
        }

        tbody tr:nth-child(even) td {
            background: #f9f9f9;
        }

        tbody tr:nth-child(even) td:first-child {
            background: #f0f0f0;
        }

        tbody tr:hover td {
            background: #fff3cd;
        }

        tbody tr:hover td:first-child {
            background: #ffe8a6;
        }

        .novel-cell {
            word-break: break-word;
        }

        .novel-title {
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 4px;
        }

        .novel-id {
            font-size: 0.8em;
            color: #999;
        }

        .date-header {
            writing-mode: horizontal-tb;
            white-space: normal;
        }

        .view-count {
            font-weight: 600;
            color: #2c3e50;
        }

        .rank-info {
            font-size: 0.8em;
            color: #666;
            margin-top: 2px;
        }

        .stats-info {
            margin-top: 30px;
            padding: 15px;
            background: #ecf0f1;
            border-radius: 6px;
            font-size: 0.9em;
            color: #333;
        }

        .stats-info strong {
            color: #2c3e50;
        }

        @media (max-width: 768px) {
            .container {
                padding: 10px;
            }

            th, td {
                padding: 8px;
                font-size: 0.8em;
            }

            th:first-child {
                min-width: 200px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>NovelPia Ranking Data</h1>
            <p>작품별 조회수 추이 (조회수 기준 내림차순)</p>
        </div>

        <div class="table-wrapper">
            <table>
                <thead>
                    <tr>
                        <th>작품명 (ID)</th>
"""

    # 날짜 헤더 추가
    for date in dates:
        html += f"                        <th class='date-header'>{date}</th>\n"

    html += """                    </tr>
                </thead>
                <tbody>
"""

    # 각 작품 행 추가
    for novel in sorted_novels:
        html += f"""                    <tr>
                        <td>
                            <div class="novel-cell">
                                <div class="novel-title">{novel['title']}</div>
                                <div class="novel-id">ID: {novel['id']}</div>
                            </div>
                        </td>
"""

        # 날짜별 조회수 추가
        for date in dates:
            view_count = novel['view_count_by_date'].get(date)
            ranking = novel['ranking_by_date'].get(date)

            if view_count is not None:
                html += f"""                        <td>
                            <div class="view-count">{format_number(view_count)}</div>
                            <div class="rank-info">#{ranking}</div>
                        </td>
"""
            else:
                html += f"""                        <td>-</td>
"""

        html += """                    </tr>
"""

    html += """                </tbody>
            </table>
        </div>

        <div class="stats-info">
            <p><strong>총 추적 작품:</strong> """ + str(len(sorted_novels)) + """ 개</p>
            <p><strong>추적 기간:</strong> """ + dates[0] + """ ~ """ + dates[-1] + """</p>
            <p><strong>추적 일수:</strong> """ + str(len(dates)) + """ 일</p>
        </div>
    </div>
</body>
</html>
"""

    return html

def main():
    print("[*] Loading data...")
    data = load_data()

    if not data:
        print("[-] No data found!")
        return

    print(f"[+] Found {len(data)} dates")

    print("[*] Generating HTML dashboard...")
    html_content = generate_html(data)

    output_path = Path("dashboard.html")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"[+] Dashboard generated: {output_path}")
    print(f"[+] Open {output_path} in your browser to view the dashboard")

if __name__ == "__main__":
    main()
