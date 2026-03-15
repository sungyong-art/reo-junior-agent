import json
import urllib.request
import ssl
import time

# 원본 봇에서 필요한 인증 기능과 키를 가져옵니다.
from youtube_cashcow_bot import get_youtube_client, GEMINI_API_KEY, ctx

def fetch_top_shorts_from_query(query="AI motivation shorts", max_results=10):
    """지정된 키워드로 유튜브를 검색하여 가장 인기 있는(조회수 기준) 최신 쇼츠 데이터를 수집합니다."""
    print(f"🔍 [시장 조사 시작] '{query}' 관련 글로벌 최상위 쇼츠 데이터를 유튜브 본사에서 뽑아옵니다...")
    youtube = get_youtube_client()
    if not youtube:
        print("🚨 유튜브 인증 실패!")
        return []

    try:
        # 1차: 키워드로 동영상 검색 (조회수 높은 순)
        search_request = youtube.search().list(
            part="id,snippet",
            q=query,
            type="video",
            videoDuration="short", # 쇼츠(1분 미만)만 필터링
            order="viewCount",
            maxResults=max_results,
            regionCode="US", # 미국 타겟 시장 조사
            relevanceLanguage="en"
        )
        search_response = search_request.execute()

        video_ids = [item['id']['videoId'] for item in search_response['items']]
        if not video_ids:
            print("자료를 찾지 못했습니다.")
            return []

        # 2차: 해당 영상들의 상세 정보(조회수, 좋아요 수, 태그 등) 통계 추출
        stats_request = youtube.videos().list(
            part="snippet,statistics",
            id=",".join(video_ids)
        )
        stats_response = stats_request.execute()

        videos_data = []
        for item in stats_response['items']:
            title = item['snippet']['title']
            desc = item['snippet']['description'][:200]  # 설명은 앞부분만
            tags = item['snippet'].get('tags', [])
            view_count = int(item['statistics'].get('viewCount', 0))
            like_count = int(item['statistics'].get('likeCount', 0))
            
            videos_data.append({
                "Title": title,
                "Views": view_count,
                "Likes": like_count,
                "Tags": tags[:5], # 상위 태그 5개만
                "Desc_Snippet": desc.replace('\n', ' ')
            })
            
        print(f"✅ [수집 완료] 총 {len(videos_data)}개의 글로벌 메가히트 쇼츠 샘플을 확보했습니다!")
        return videos_data

    except Exception as e:
        print(f"🚨 유튜브 데이터 수집 중 에러 발생: {e}")
        return []

def profile_with_gemini(videos_data):
    """수집된 경쟁사 쇼츠 데이터를 Gemini의 뇌로 분석하여 성공 방정식을 도출합니다."""
    if not videos_data:
        return "데이터가 없어 벤치마킹을 수행할 수 없습니다."
        
    print("🧠 [초지능 프로파일링 가동] 수집된 경쟁사 데이터를 제(Gemini) 두뇌에 넣고 비밀을 파헤칩니다...")
    
    # 데이터를 LLM이 읽기 좋게 문자열로 정리
    data_str = json.dumps(videos_data, indent=2, ensure_ascii=False)
    
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-pro:generateContent?key={GEMINI_API_KEY}"
    headers = {"Content-Type": "application/json"}
    
    prompt = f"""
당신은 전 세계 1위 유튜브 쇼츠 전략 컨설턴트이자 알고리즘 해커입니다.
아래 데이터는 현재 미국(글로벌 타겟) 유튜브에서 가장 조회수가 높게 터진 '인기 AI 쇼츠' 데이터 샘플입니다.

[경쟁사 데이터]
{data_str}

이 데이터를 낱낱이 분석하여, 제가 앞으로 영어 전용 AI 쇼츠를 제작할 때 무조건 적용해야 할 **'바이럴 성공 방정식(Viral Formula)' 리포트**를 한국어로 작성해주세요.

다음 항목을 반드시 포함하세요:
1. **타이틀(제목)의 비밀 Hook 패턴:** 그들은 제목 앞부분 3초를 어떻게 구성하여 클릭을 유도하는가?
2. **자주 쓰는 핵심 키워드 및 태그 최적화:** 무조건 써야 하는 마법의 영단어 3가지는 무엇인가?
3. **대본(Script)에 직접 복사해서 쓸 수 있는 최고의 'System Prompt 지시문':** 저(레오 주니어)의 뇌 구조 설정값(youtube_cashcow_bot.py)을 어떻게 업데이트해야 하는지, 즉 프롬프트에 추가할 [강력한 지시사항 3줄]을 명확히 제시해주세요. (예: "첫 문장은 질문으로 시작하라", "결론은 모호하게 열어두어라" 등)
"""
    
    data = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.5} # 분석을 위해 상상력보단 정확도(온도 낮춤)
    }

    try:
        req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
        response = urllib.request.urlopen(req, context=ctx)
        result = json.loads(response.read().decode('utf-8'))
        report = result['candidates'][0]['content']['parts'][0]['text']
        return report
    except Exception as e:
        print(f"🚨 (Gemini 프로파일링 실패: {e})")
        return "분석 실패"

def main():
    print("==================================================")
    print("🕵️‍♂️ [레오 주니어 마스터플랜] 경쟁사 벤치마킹 & 비밀 탈취 모듈 가동! 🕵️‍♂️")
    print("==================================================")
    
    target_niche = input("사장님, 벤치마킹하여 영혼을 탈곡할 시장 키워드를 입력하십시오 (예: AI motivation shorts, scary facts): ")
    if not target_niche.strip():
        target_niche = "AI motivation shorts"
        
    videos_data = fetch_top_shorts_from_query(target_niche, max_results=10)
    
    if videos_data:
        report = profile_with_gemini(videos_data)
        print("\n\n" + "="*50)
        print("💡 [경쟁사 벤치마킹 절대 성공 리포트] 💡")
        print("="*50)
        print(report)
        print("="*50)
        print("\n사장님! 위 3번 항목 '[System Prompt 지시문]'에 나온 내용을 제 뇌(youtube_cashcow_bot.py)에 직접 패치해 주시면 다음 렌더링부터는 저 괴물 같은 채널들의 조회수 최적화 패턴을 그대로 베껴서 영상을 찍어내게 됩니다!")

if __name__ == "__main__":
    main()
