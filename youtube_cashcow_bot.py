import os
import datetime
import json
import requests
import re
from dotenv import load_dotenv

# moviepy 1.0.3 compatibility with Pillow 10+
import PIL.Image
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = getattr(PIL.Image, 'Resampling', PIL.Image).LANCZOS

import builtins
class SafeSetattrBuiltin:
    def __enter__(self):
        self.orig = builtins.setattr
        def safe_setattr(obj, name, value):
            try:
                self.orig(obj, name, value)
            except AttributeError as e:
                if name == '__module__': pass
                else: raise e
        builtins.setattr = safe_setattr
    def __exit__(self, exc_type, exc_val, exc_tb):
        builtins.setattr = self.orig

with SafeSetattrBuiltin():
    from moviepy.editor import ImageClip, AudioFileClip, TextClip, ColorClip, CompositeVideoClip

# .env 환경 변수 로드
load_dotenv()

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")

# 설정
VOICE_ID = "EXAVITQu4vr4xnSDxMaL" # 감정이 풍부한/거친 목소리를 가진 보이스 ID
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

class YouTubeAutoBot_HamzziStyle:
    def __init__(self):
        pass
        
    def read_todays_trend_prompt(self):
        """오늘 아침 6시에 생성된 트렌드 분석 보고서에서 첫 번째 기획안(프롬프트)을 파싱하여 가져옵니다."""
        print("📋 [0/5] 오늘자 트렌드 보고서(기획안)를 스캔합니다...")
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        # 메인 에이전트가 생성한 폴더 경로 (절대경로)
        trend_dir = r"C:\Users\UserK\sungyong\Daily_Trend_Reports"
        filepath = os.path.join(trend_dir, f"Trend_Report_{today}.md")
        
        default_prompt = "매일 야근하며 완성한 기획안을 '별거 아니네' 폄하하는 상사를 보고 속으로 분노하는 햄스터의 30초 독백 쇼츠 대본을 써줘. 겉은 귀엽고 속으론 빡친 겉바속촉 스타일로."

        if not os.path.exists(filepath):
            print(f"⚠️ 오늘자({today}) 트렌드 보고서를 찾을 수 없습니다. 기본 프롬프트로 진행합니다.")
            return default_prompt
            
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 정규식 패턴: "**프롬프트:**" 또는 "**프롬프트**:" 뒤의 내용을 찾음 (첫 번째 아이디어만)
            match = re.search(r'\*\*프롬프트:\*\*\s*(.+?)(?=\n\n|\*$)', content, re.IGNORECASE | re.DOTALL)
            if match:
                extracted = match.group(1).strip()
                # 불필요한 따옴표 제커
                extracted = extracted.strip('"').strip("'")
                print("✅ 오늘의 프롬프트 추출 성공:\n", extracted)
                return extracted
            else:
                print("⚠️ 보고서에서 **프롬프트:** 항목을 파싱할 수 없습니다. 기본 프롬프트 사용.")
                return default_prompt
        except Exception as e:
            print(f"❌ 보고서 파싱 실패: {e}")
            return default_prompt

    def generate_script(self, base_prompt):
        """[긴급 복제 모드] Gemini 호출 대신, 하드코딩된 완벽 복제본을 리턴합니다."""
        print("🎯 [1/5] 타겟 복제 모드: 원본 영상(HWYrdx4PhV8)의 텍스트와 프롬프트를 정확히 복제합니다.")
        return {
            "top_text_line1": "지금 당신의 속마음",
            "top_text_line2": "겉은 순둥이, 속은 킬러",
            "script": "다들 내가 세상 순둥이인 줄 알지? 근데 속으로는 이미 다 찢어발기는 킬러인 거 아무도 모르겠지. 하, 오늘도 평화로운 척 하느라 피곤하다. 거 봐. 다들 속으로는 킬러잖아.",
            "image_prompt": "A cute adorable anime chibi character plush toy hanging on a car rearview mirror, angry but cute expression, safe for work, high quality 2d cartoon vector illustration, perfectly centered, NO HANDS, NO FINGERS",
            "bottom_text": "거 봐. 속으로는"
        }

    def generate_image(self, prompt, output_filename="background.jpg"):
        """무료 AI 이미지 서버에서 배경 이미지 생성 또는 Pexels 대체"""
        print("🎨 [2/5] 피사체(햄스터/동물) 이미지 렌더링 중...")
        import urllib.parse
        import random
        # 1. 1차 시도 (Pollinations AI)
        # 캐릭터가 잘리지 않게 전신 풀샷과 중앙 배치를 강제합니다.
        safe_prompt = urllib.parse.quote(prompt + " simple 2d cartoon anime meme style vector illustration flat colors white background, FULL BODY SHOT, zoomed out, character completely entirely visible, centered")
        url = f"https://image.pollinations.ai/prompt/{safe_prompt}?width=1080&height=1080&nologo=True"
        try:
            resp = requests.get(url, timeout=15)
            if resp.status_code == 200:
                filepath = os.path.join(OUTPUT_DIR, output_filename)
                with open(filepath, "wb") as f:
                    f.write(resp.content)
                print(f"✅ 이미지 생성 완료 (Pollinations): {filepath}")
                return filepath
        except Exception as e:
            pass
            
        print("🚨 직접 생성 실패. Pexels에서 무작위 만화 일러스트로 대체합니다.")
        try:
            query = "cartoon animal illustration"
            pexels_url = f"https://api.pexels.com/v1/search?query={urllib.parse.quote(query)}&per_page=15"
            headers = {"Authorization": PEXELS_API_KEY}
            res = requests.get(pexels_url, headers=headers)
            if res.status_code == 200 and 'photos' in res.json() and res.json()['photos']:
                photos = res.json()['photos']
                img_url = random.choice(photos)['src']['large2x']
                resp = requests.get(img_url)
                if resp.status_code == 200:
                    filepath = os.path.join(OUTPUT_DIR, output_filename)
                    with open(filepath, "wb") as f:
                        f.write(resp.content)
                    print(f"✅ 이미지 다운로드 완료 (Pexels): {filepath}")
                    return filepath
        except Exception as e:
             print(f"🚨 Pexels 통신 에러: {e}")
        return None

    def generate_voice(self, text, output_filename="voice.mp3"):
        """ElevenLabs TTS로 독백 음성 생성 (감정 연기 포함)"""
        print("🎙️ [3/5] 성우 음성(TTS) 생성 중...")
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": ELEVENLABS_API_KEY
        }
        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.4, 
                "similarity_boost": 0.8
            }
        }
        
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            filepath = os.path.join(OUTPUT_DIR, output_filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)
            print(f"✅ 음성 생성 완료: {filepath}")
            return filepath
        else:
            print(f"❌ 음성 생성 실패: {response.text}")
            return None

    def make_video(self, script_data, audio_path, bg_image_path, output_filename="final_shorts.mp4"):
        print("🎬 [4/5] 영상 렌더링 시작 (오리지널 정서불안김햄찌 레이아웃 적용)...")
        from PIL import Image, ImageDraw, ImageFont
        import numpy as np
        
        def make_transparent_clip(pil_img, duration, start_time=0.0):
            r, g, b, a = pil_img.split()
            rgb_arr = np.array(Image.merge('RGB', (r, g, b)))
            mask_arr = np.array(a) / 255.0
            clip = ImageClip(rgb_arr).set_mask(ImageClip(mask_arr, ismask=True))
            return clip.set_duration(duration).set_start(start_time)
            
        try:
            audio_clip = AudioFileClip(audio_path)
            duration = audio_clip.duration
            
            # 1. 1080x1920 꽉 차는 검은색 베이스 (상하단 Black Bars가 자연스럽게 생김)
            bg_clip = ColorClip(size=(1080, 1920), color=(0, 0, 0)).set_duration(duration)
            clips = [bg_clip]
            
            # 2. 중심 동물 이미지
            if bg_image_path and os.path.exists(bg_image_path):
                import math
                img_clip = ImageClip(bg_image_path)
                # 가로/세로 중 더 긴 쪽을 기준으로 리사이징하여 화면(텍스트)을 침범하지 않게 합니다.
                if img_clip.h > img_clip.w:
                    img_clip = img_clip.resize(height=800)
                else:
                    img_clip = img_clip.resize(width=900)
                
                # 정서불안 바이브 (상하 덜덜덜 진동) 원복
                base_y = 1920 / 2 - img_clip.h / 2
                def vibrate_pos(t):
                    return ('center', base_y + math.sin(t * 15) * 12)
                
                img_clip = img_clip.set_position(vibrate_pos).set_duration(duration)
                clips.append(img_clip)
            
            # 3. 고정 텍스트 오버레이 (상단 1,2줄 + 하단 채널명)
            def get_font(size):
                try: 
                    # 한글 깨짐 방지 맑은고딕 볼드체 
                    return ImageFont.truetype("C:\\Windows\\Fonts\\malgunbd.ttf", size)
                except: 
                    try: return ImageFont.truetype("malgun.ttf", size)
                    except: return ImageFont.load_default()
                    
            overlay_img = Image.new('RGBA', (1080, 1920), (0,0,0,0))
            draw = ImageDraw.Draw(overlay_img)
            
            font_title = get_font(95)
            font_bottom = get_font(70)
            
            # [상단 텍스트 1줄] 흰색 (원본 비율 맞춤)
            text1 = script_data.get('top_text_line1', '지금 이 순간')
            bbox1 = draw.textbbox((0, 0), text1, font=font_title)
            w1 = bbox1[2] - bbox1[0]
            draw.text(((1080-w1)/2, 110), text1, font=font_title, fill=(255,255,255,255))
            
            # [상단 텍스트 2줄] 하단 노란색 (위 텍스트 바로 밑)
            text2 = script_data.get('top_text_line2', '아마도 당신의 모습')
            bbox2 = draw.textbbox((0, 0), text2, font=font_title)
            w2 = bbox2[2] - bbox2[0]
            draw.text(((1080-w2)/2, 235), text2, font=font_title, fill=(255,240,0,255))
            
            # [하단 중심 텍스트] (이미지 아래 노란색)
            bottom_txt = script_data.get('bottom_text')
            if bottom_txt:
                bbox_b = draw.textbbox((0, 0), bottom_txt, font=font_title)
                wb = bbox_b[2] - bbox_b[0]
                draw.text(((1080-wb)/2, 1400), bottom_txt, font=font_title, fill=(255,240,0,255))
            
            # [하단 채널명 텍스트] (원본처럼 재생바 위쪽, y=1680)
            text_bottom = "정서불안 레오주니어"
            bbox3 = draw.textbbox((0, 0), text_bottom, font=font_bottom)
            w3 = bbox3[2] - bbox3[0]
            draw.text(((1080-w3)/2, 1680), text_bottom, font=font_bottom, fill=(180,180,180,255))
            
            fixed_text_clip = make_transparent_clip(overlay_img, duration)
            clips.append(fixed_text_clip)
            
            # 4. 자막 생성 (숏츠 영상 중심에 나오는 노란색 타격감 자막)
            script_text = script_data.get('script', '')
            words = script_text.replace('\n', ' ').split()
            # 1~2단어씩 짧게 잘라서 템포 빠른 자막
            chunks = [" ".join(words[i:i+3]) for i in range(0, len(words), 3)]
            total_chars = sum(len(c) for c in chunks)
            
            current_time = 0.0
            font_subtitle = get_font(80) # 조금 줄임
            
            for chunk in chunks:
                chunk_dur = duration * (len(chunk) / (total_chars + 1e-5))
                sub_img = Image.new('RGBA', (1080, 1920), (0,0,0,0))
                sub_draw = ImageDraw.Draw(sub_img)
                
                bbox = sub_draw.textbbox((0, 0), chunk, font=font_subtitle)
                sw = bbox[2] - bbox[0]
                sh = bbox[3] - bbox[1]
                sx = (1080 - sw) / 2
                
                # 영상 중심부(동물 이미지 하단 가장자리)에 맞게 배치 (y=1380 부근)
                sy = 1380 
                
                # 검게 윤곽선(Stroke)을 두껍게 그립니다 (그림자 효과)
                outline_color = (0,0,0,255)
                for adj1 in [-5, 0, 5]:
                    for adj2 in [-5, 0, 5]:
                        sub_draw.text((sx+adj1, sy+adj2), chunk, font=font_subtitle, fill=outline_color)
                
                # 메인 자막 (노란색 질감)
                sub_draw.text((sx, sy), chunk, font=font_subtitle, fill=(255, 230, 20, 255))
                
                sub_clip = make_transparent_clip(sub_img, chunk_dur, current_time)
                clips.append(sub_clip)
                current_time += chunk_dur
                
            # 5. 비디오 클립에 오디오 입히기
            final_clip = CompositeVideoClip(clips).set_audio(audio_clip)
            
            output_path = os.path.join(OUTPUT_DIR, output_filename)
            final_clip.write_videofile(
                output_path, 
                fps=24, 
                codec="libx264", 
                audio_codec="aac",
                logger=None 
            )
            print(f"✅ 영상 렌더링 완료: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ 영상 생성 에러: {e}")
            import traceback
            traceback.print_exc()
            return None

    def run_pipeline(self):
        print("===================================================================")
        print("🚀 [레오 주니어] 완전 자율형 트렌드 수익화 무인 파이프라인 가동!!")
        print("===================================================================\n")
        
        # 0. 매일 아침 생성된 추천 기획안 추출
        base_prompt = self.read_todays_trend_prompt()
        
        # 1. 기획/대본
        script_data = self.generate_script(base_prompt)
        if not script_data: return
        
        # 2. 이미지 
        image_prompt = script_data.get('image_prompt', 'A simple 2D cartoon anime meme style drawing of a highly stressed hamster at an office desk, white background')
        bg_image_path = self.generate_image(image_prompt)
        
        # 3. 음성
        audio_path = self.generate_voice(script_data.get('script', ''))
        if not audio_path: return
        
        # 4. 영상 합치기
        video_path = self.make_video(script_data, audio_path, bg_image_path)
        
        # 5. 유튜브 업로드 (자동화를 위한 연결 고리)
        print("\n📈 [5/5] 영상 제작 완료! 지금 즉시사장님께 보고합니다.")
        if video_path:
            abs_path = os.path.abspath(video_path)
            print(f"✅ 결과물 파일 (바로 업로드 가능): {abs_path}")
            print("\n*** 🔔 사장님!! 레오 주니어가 영상을 뽑았습니다. 렌더링 파일 확인해 주십쇼!! ***")
            
if __name__ == "__main__":
    bot = YouTubeAutoBot_HamzziStyle()
    bot.run_pipeline()
