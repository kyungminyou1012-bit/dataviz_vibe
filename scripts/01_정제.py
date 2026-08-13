# 핀테크 결제 원본 데이터(01_핀테크결제_dirty.csv)를 정제해
# data/핀테크_정제완료.csv 로 저장하는 스크립트.
# 정제 순서는 CLAUDE.md 규칙에 따라 반드시 아래 세 단계 순서를 지킨다:
#   1) 범주 컬럼 결측 채우기 -> 2) 거래일시/거래금액 결측 행 삭제 -> 3) 완전 중복 제거
# 순서를 바꾸면 남는 행 수가 달라지므로 절대 바꾸지 않는다.

import os
import pandas as pd

# 스크립트 파일이 scripts 폴더에 있으므로 ".." 로 프로젝트 루트로 이동한다.
# 이 줄이 없으면 다른 폴더에서 실행했을 때 "data/..." 경로를 못 찾아 FileNotFoundError 가 난다.
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

RAW_PATH = os.path.join("data", "01_핀테크결제_dirty.csv")
OUT_PATH = os.path.join("data", "핀테크_정제완료.csv")

df = pd.read_csv(RAW_PATH, encoding="utf-8-sig")
print(f"[원본] {len(df)}행 로드: {RAW_PATH}")

# --- 1단계: 범주 컬럼 결측 채우기 -------------------------------------------
# 결제수단·지역은 값이 없어도 "알수없음"으로 채워서 행을 보존한다.
# 연령대는 다른 범주와 구분해 "미상"으로 채운다 (연령 정보 자체가 다른 성격이라 별도 값 사용).
# 여기서 행을 지우면 안 된다 -> 다음 단계(결측 행 삭제)와 순서가 바뀌어 최종 행수가 달라진다.
before = len(df)
df["결제수단"] = df["결제수단"].fillna("알수없음")
df["지역"] = df["지역"].fillna("알수없음")
df["연령대"] = df["연령대"].fillna("미상")
print(f"[1단계] 범주 결측 채움 완료 (행수 변화 없음: {len(df)}행)")

# --- 2단계: 거래일시·거래금액 결측 행 삭제 -----------------------------------
# 거래금액이 없으면 합계 계산에 넣을 수 없고, 거래일시가 없으면 월별 집계를 할 수 없다.
# 따라서 이 두 컬럼 중 하나라도 비어 있는 행은 분석에 쓸 수 없어 삭제한다.
before = len(df)
df = df.dropna(subset=["거래일시", "거래금액"])
print(f"[2단계] 거래일시/거래금액 결측 행 삭제: {before}행 -> {len(df)}행 ({before - len(df)}행 감소)")

# --- 3단계: 완전 중복 제거 (반드시 마지막) -----------------------------------
# 모든 컬럼 값이 동일한 행만 중복으로 보고 첫 번째 행만 남긴다.
# 1·2단계를 먼저 거쳐야 중복 판정 대상 행 구성이 CLAUDE.md 기준과 일치한다.
before = len(df)
df = df.drop_duplicates(keep="first")
print(f"[3단계] 완전 중복 제거: {before}행 -> {len(df)}행 ({before - len(df)}행 감소)")

# 저장 폴더(data)는 이미 존재하지만, 다른 환경에서도 안전하게 동작하도록 확인한다.
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
df.to_csv(OUT_PATH, index=False, encoding="utf-8-sig")

print(f"[완료] 최종 {len(df)}행 저장 -> {OUT_PATH}")
