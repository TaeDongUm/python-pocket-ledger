# python-pocket-ledger

Python 표준 라이브러리로 만드는 콘솔 용돈 기입장입니다. 

`python -m budget_app list --limit 3`은 최근 거래를 최대 3건 표시합니다.
`--limit`을 생략하면 최대 10건을 표시합니다. 거래 날짜가 최근인 순서대로
표시하고, 날짜가 같으면 JSONL 파일에 나중에 기록된 거래를 먼저 표시합니다.

`python -m budget_app search --from 2024-01-01 --to 2024-01-31 --category food --type expense --q lunch --tag meal`처럼 검색 조건을 조합할 수 있습니다.
날짜 범위에는 양 끝 날짜가 포함됩니다. 메모 키워드는 대소문자를 무시하고 부분 일치로, 태그는 이름이 정확히 일치하는지 확인합니다. 결과는 목록과 같은 최신순으로 표시합니다.

`python -m budget_app summary --month 2024-01 --top 3`은 해당 월의 총수입, 총지출, 잔액과 지출 상위 카테고리를 표시합니다.
`--top`의 기본값은 5이며, 지출 합계가 같으면 카테고리 이름 순으로 표시합니다.

`python -m budget_app budget set --month 2024-01 --amount 500000`으로 월 예산을 설정합니다.
같은 달의 예산을 다시 설정하면 기존 금액을 갱신합니다. `summary`에 예산 사용률이
표시되며, 지출이 예산을 넘으면 초과액을 안내합니다.

`python -m budget_app update --id <id> --amount 15000 --memo "점심"`은 지정한 필드만 수정합니다.
`--memo ""`와 `--tags ""`로 메모와 태그를 지울 수 있습니다. `python -m budget_app delete --id <id>`는 해당 거래를 삭제합니다.

### CSV 가져오기와 내보내기

- 가져오기 예시 `python -m budget_app import --from input.csv`
- 내보내기 예시 `python -m budget_app export --out output.csv --month 2024-01`
- 날짜 범위 예시 `python -m budget_app export --out output.csv --from 2024-01-01 --to 2024-01-31`

CSV는 UTF-8과 헤더를 사용합니다. 열 순서는 `date,type,category,amount,memo,tags`이며, 마지막 두 열은 가져올 때 생략할 수 있습니다. 날짜는 `YYYY-MM-DD`, 타입은 `income` 또는 `expense`, 카테고리는 등록된 이름, 금액은 양의 정수입니다. 태그가 여러 개면 한 필드에 쉼표로 구분합니다.

가져올 때 거래 ID를 새로 발급합니다. 잘못된 행이 하나라도 있으면 전체 가져오기를 취소하고 오류 위치를 표시합니다. 성공하면 `imported`와 `skipped` 건수를 출력합니다. 내보낼 때는 월이나 날짜 범위 중 하나를 지정하며, 날짜 범위는 양 끝을 포함합니다.

## 작업 체크리스트

0. 구현 정책 확정
- [x] Python 3.10 이상·표준 라이브러리만 사용
- [x] 실행 명령을 python -m budget_app <command> [options]로 확정
- [x] 기본 저장 위치를 실행 디렉터리의 ./data로 정하고 --data-dir 지원
- [x] 저장 파일을 transactions.jsonl, categories.jsonl, budgets.jsonl로 통일
- [x] 기본 카테고리 자동 생성 및 사용 중인 카테고리 삭제 거부 정책 확정
- [x] update는 옵션 방식으로 고정
- [x] “최신순”을 거래 날짜 내림차순, 같은 날짜일 때의 순서까지 정의
- [x] CSV import 오류 정책 확정: 유효 행만 반영할지, 파일 전체를 취소할지 결정

1. 프로젝트 구조와 CLI
- [x] budget_app/__main__.py로 모듈 실행 지원
- [x] CLI·모델·저장소·서비스를 최소 3개 이상의 모듈로 분리
- [x] add/list/search/summary/budget/category/update/delete/import/export 명령 등록
- [x] 보너스 명령 backup과 반복 거래 명령 등록
- [x] 루트·모든 명령·하위 명령의 --help 확인
- [x] 옵션 이름을 --data-dir, --limit, --from처럼 --로 통일
- [x] 정상 종료 코드 0, 오류 종료 코드 0이 아닌 값 확인

2. 거래 모델과 공통 검증
- [x] Transaction을 dataclass로 정의하고 ID·타입·날짜·금액·카테고리·메모·태그 포함
- [x] 주요 함수와 반환값에 타입 힌트 적용
- [x] 실제 달력에 존재하는 YYYY-MM-DD 날짜만 허용
- [x] 월 입력은 YYYY-MM 형식과 유효한 월인지 검증
- [x] 타입은 income/`expense`만 허용
- [x] 금액과 예산은 양의 정수만 허용
- [x] 카테고리 존재 여부, 빈 이름, 중복 이름 검증
- [x] 태그의 입력·저장·CSV 변환 규칙 통일
- [x] --limit·`--top`은 양의 정수, 시작일은 종료일 이하인지 검증

3. JSONL 저장소와 첫 실행
- [x] ./data 및 JSONL 파일 3개를 첫 실행에 생성
- [x] 기본 카테고리를 최초 한 번만 등록
- [x] 거래·카테고리·예산을 각각 종료 후에도 유지
- [x] 거래를 한 줄씩 읽는 yield 기반 제너레이터 구현
- [x] 거래 추가 시 유일한 ID를 생성하고 한 줄씩 저장
- [x] 잘못된 JSONL 행은 파일명·행 번호·해결 힌트와 함께 오류 처리
- [x] 저장 파일이 없거나 읽기·쓰기 권한이 없을 때 사용자용 오류 처리

4. 카테고리와 거래 추가
- [x] category add/list/remove 구현
- [x] category add에서 대화형 입력 제공
- [x] 사용 중인 카테고리 삭제 차단
- [x] add에서 날짜·타입·카테고리·금액·메모·태그를 순서대로 입력
- [x] 미등록 카테고리와 잘못된 값은 재입력 또는 명확한 오류 안내
- [x] 추가 성공 시 생성된 거래 ID 출력
- [x] 재실행 후 카테고리와 거래가 유지되는지 확인

5. 목록과 검색
- [x] list --limit N 및 기본 제한 건수 구현
- [x] 거래를 최신순으로 출력
- [x] 파일 전체를 거래 객체 리스트로 적재하지 않는 정렬·조회 방식 구현
- [x] search에 --from, --to, --category, --type, --q, --tag 적용
- [x] 검색 조건을 동시에 적용하고 결과를 최신순 출력
- [x] 결과가 없을 때 안내 출력
- [x] 데이터가 많은 경우에도 스트리밍 처리가 유지되는지 확인

6. 월별 요약과 예산
- [x] summary --month YYYY-MM --top N 구현
- [x] 총수입·총지출·잔액 계산
- [x] 카테고리별 지출 합계 TOP N 출력
- [x] 해당 월 거래가 없으면 “데이터 없음” 출력
- [x] budget set --month YYYY-MM --amount 금액 구현 및 영구 저장
- [x] 예산이 있을 때 사용률 표시
- [x] 지출이 예산을 초과할 때 경고 표시
- [x] 프로그램 재실행 후에도 예산과 요약 결과 확인

7. 거래 수정과 삭제
- [x] update --id <id>와 변경할 필드 옵션 구현
- [x] 지정한 필드만 변경하고 수정 결과 전체를 다시 검증
- [x] delete --id <id> 구현
- [x] 존재하지 않는 ID는 “없는 데이터” 메시지와 오류 코드 반환
- [x] 변경 결과를 같은 폴더의 임시 파일에 스트리밍 기록
- [x] 쓰기가 끝난 뒤 os.replace로 원자적으로 교체
- [x] 실패 시 원본 보존과 임시 파일 정리 확인

8. CSV 가져오기와 내보내기
- [x] CSV 열을 date,type,category,amount,memo,tags로 고정
- [x] UTF-8, 헤더 포함, 필수 열 존재 여부 검증
- [x] import --from <csv>에서 행별 날짜·타입·카테고리·금액 검증
- [x] 가져온 거래에 새 ID 부여
- [x] 확정한 오류 행 정책에 따라 반영하고 imported·`skipped` 건수 출력
- [x] export --out <csv> 구현
- [x] export에 --month 또는 --from/`--to` 조건 필수화
- [x] 내보낸 CSV를 다시 가져와 스키마와 데이터가 맞는지 확인

9. 데코레이터와 오류 처리
- [x] 로그·실행 시간·예외 처리 중 공통 관심사 데코레이터 1개 이상 구현
- [x] functools.wraps를 적용하고 실제 함수에 데코레이터 사용
- [x] 예상 가능한 오류는 스택트레이스 대신 원인과 해결 힌트 출력
- [x] 잘못된 입력·손상된 파일·없는 ID·없는 CSV의 오류 종료 코드 확인


## 1. 실행 준비

프로젝트 최상위 폴더(README.md가 있는 위치)에서 아래 순서대로 실행합니다. macOS/Linux의 Bash 또는 zsh 기준입니다.

```bash
python3 --version
python3 -m budget_app --help
DEMO=$(mktemp -d)
echo "$DEMO"
```

Python 3.10 이상이 필요하며 별도의 설치는 필요하지 않습니다. `DEMO`는 평가용 임시 데이터 폴더입니다. 모든 시연 명령의 앞에 `--data-dir "$DEMO"`를 지정하여 실제 가계부 데이터와 분리합니다. 이후 명령은 같은 터미널에서 실행합니다.

## 2. 첫 실행 및 카테고리 관리

```bash
python3 -m budget_app --data-dir "$DEMO" category list
ls "$DEMO"
```

예상 출력:

```text
- food
- transport
- housing
- salary
- etc
```

저장 파일은 `transactions.jsonl`, `categories.jsonl`, `budgets.jsonl`입니다. 최초 실행 시 기본 카테고리가 생성됩니다.

새 카테고리를 추가합니다.

```bash
python3 -m budget_app --data-dir "$DEMO" category add
```

```text
카테고리명: books
[저장 완료] category=books
```

```bash
python3 -m budget_app --data-dir "$DEMO" category list
python3 -m budget_app --data-dir "$DEMO" category remove --name books
python3 -m budget_app --data-dir "$DEMO" category list
```

**확인:** 추가한 books가 목록에 나타나고, 삭제 후 사라집니다. 다시 프로그램을 실행해도 저장된 카테고리가 유지됩니다.

## 3. 거래 추가 (add)

아래 명령을 세 번 실행합니다. 매번 표의 값을 순서대로 입력합니다. 비워 둔 입력은 Enter를 누릅니다.

```bash
python3 -m budget_app --data-dir "$DEMO" add
```

| 입력 순서 | 거래 A: 식비 | 거래 B: 용돈 | 거래 C: 교통비 |
|---|---|---|---|
| 날짜 | 2024-01-15 | 2024-01-12 | 2024-01-15 |
| 타입 | expense | income | expense |
| 카테고리 | food | salary | transport |
| 금액 | 15000 | 50000 | 5000 |
| 메모 | lunch | allowance | bus |
| 태그 | meal | (Enter) | commute |

실행 예시 (거래 A):

```text
날짜(YYYY-MM-DD): 2024-01-15
타입(income/expense): expense
카테고리: food
금액(양의 정수): 15000
메모(선택): lunch
태그(선택, 쉼표로 구분): meal
[저장 완료] id=TX-<자동 생성 ID>
```

`TX-<자동 생성 ID>`는 설명용 표기입니다. 실제 UUID 기반 ID는 실행마다 달라집니다.

```bash
cat "$DEMO/transactions.jsonl"
```

**확인:** 3개의 거래가 각각 JSONL 한 줄로 기록됩니다. 같은 날짜를 두 번 입력하고 과거 날짜를 중간에 입력한 이유는 최신순 정렬을 함께 검증하기 위해서입니다.

## 4. 거래 목록 (list)

```bash
python3 -m budget_app --data-dir "$DEMO" list --limit 2
python3 -m budget_app --data-dir "$DEMO" list
```

첫 번째 명령의 예상 출력 (ID는 설명용):

```text
TX-C | 2024-01-15 | expense | transport | 5000 | bus
TX-A | 2024-01-15 | expense | food | 15000 | lunch
```

두 번째 명령은 세 건 모두 표시합니다. 기본 제한은 10건입니다.

**확인:** 거래 날짜가 최근인 순서로 출력됩니다. 같은 날짜라면 나중에 기록된 거래 C가 거래 A보다 먼저 표시됩니다. 파일을 순차적으로 읽고 `heapq.nlargest`로 필요한 건수만 선별합니다.

## 5. 거래 검색 (search)

```bash
python3 -m budget_app --data-dir "$DEMO" search --type expense
python3 -m budget_app --data-dir "$DEMO" search --from 2024-01-01 --to 2024-01-31 --category food --type expense --q LUNCH --tag meal
python3 -m budget_app --data-dir "$DEMO" search --q nonexistent
```

두 번째 명령의 예상 출력:

```text
TX-A | 2024-01-15 | expense | food | 15000 | lunch
```

세 번째 명령:

```text
검색 조건에 맞는 거래가 없습니다.
```

**확인:** 여러 조건이 동시에 적용되며, 메모는 대소문자를 무시한 부분 일치, 태그는 정확히 일치합니다. 검색 결과는 임시 SQLite 저장 공간에서 최신순으로 정렬하며 영구 저장 형식은 JSONL입니다.

## 6. 월별 요약 (summary)

```bash
python3 -m budget_app --data-dir "$DEMO" summary --month 2024-01 --top 2
python3 -m budget_app --data-dir "$DEMO" summary --month 2024-02
```

첫 번째 명령의 예상 출력:

```text
총 수입: 50000원
총 지출: 20000원
잔액: 30000원
지출 TOP 2
1) food 15000원
2) transport 5000원
```

두 번째 명령의 예상 출력:

```text
2024-02 데이터 없음
```

**확인:** 수입과 지출을 구분하여 합산하고 잔액과 카테고리별 지출 순위를 계산합니다.

## 7. 월별 예산 (budget)

```bash
python3 -m budget_app --data-dir "$DEMO" budget set --month 2024-01 --amount 15000
python3 -m budget_app --data-dir "$DEMO" summary --month 2024-01 --top 2
```

예상 출력:

```text
[저장 완료] 2024-01 예산 15000원
```

요약 결과에 다음 항목이 추가됩니다.

```text
예산: 15000원 (사용률 133.3%)
[경고] 월 예산을 5000원 초과했습니다.
```

같은 월 예산을 다시 설정합니다.

```bash
python3 -m budget_app --data-dir "$DEMO" budget set --month 2024-01 --amount 20000
python3 -m budget_app --data-dir "$DEMO" summary --month 2024-01
```

**확인:** 예산 사용률은 100.0%로 표시되며, 예산과 지출이 같으므로 초과 경고는 나타나지 않습니다. `budgets.jsonl`에 해당 월의 금액이 갱신됩니다.

## 8. 거래 수정 (update)

실제 ID를 조회한 뒤 거래 A의 ID를 변수에 저장합니다. 다음 명령은 JSONL 첫 번째 거래에서 ID를 읽습니다.

```bash
A_ID=$(python3 -c 'import json,sys; print(json.loads(open(sys.argv[1], encoding="utf-8").readline())["id"])' "$DEMO/transactions.jsonl")
echo "$A_ID"
python3 -m budget_app --data-dir "$DEMO" update --id "$A_ID" --amount 12000 --memo "lunch updated"
python3 -m budget_app --data-dir "$DEMO" search --category food
```

예상 출력:

```text
[수정 완료] id=TX-<실제 거래 A의 ID>
TX-A | 2024-01-15 | expense | food | 12000 | lunch updated
```

수정 불가 상황도 검증합니다.

```bash
cp "$DEMO/transactions.jsonl" "$DEMO/before-update.jsonl"
python3 -m budget_app --data-dir "$DEMO" update --id "$A_ID" --date 2024-02-30
echo $?
cmp "$DEMO/before-update.jsonl" "$DEMO/transactions.jsonl"
```

**확인:** 잘못된 날짜는 오류 코드 1로 종료하며, cmp는 차이가 없으면 아무것도 출력하지 않습니다. 원본 파일이 보존된 것입니다. 정상 수정은 전달한 필드만 변경합니다.

## 9. 거래 삭제 (delete) 및 카테고리 참조 보호

```bash
python3 -m budget_app --data-dir "$DEMO" category remove --name food
echo $?
```

예상 출력:

```text
[오류] 거래에서 사용 중인 카테고리입니다: food
[힌트] category list로 등록된 카테고리를 확인하세요.
1
```

교통비 거래 C의 ID를 얻어 삭제합니다.

```bash
C_ID=$(python3 -c 'import json,sys; print(next(r["id"] for r in map(json.loads,open(sys.argv[1],encoding="utf-8")) if r["category"]=="transport"))' "$DEMO/transactions.jsonl")
python3 -m budget_app --data-dir "$DEMO" delete --id "$C_ID"
python3 -m budget_app --data-dir "$DEMO" list
python3 -m budget_app --data-dir "$DEMO" delete --id "$C_ID"
echo $?
```

**확인:** 최초 삭제 후 목록에는 거래 A와 B만 남습니다. 같은 ID로 다시 삭제하면 없는 거래라는 오류와 종료 코드 1이 출력됩니다. 수정·삭제는 임시 파일에 변경 결과 전체를 쓴 뒤 `os.replace()`로 교체합니다.

## 10. CSV 내보내기 (export)

```bash
python3 -m budget_app --data-dir "$DEMO" export --out "$DEMO/export.csv" --month 2024-01
cat "$DEMO/export.csv"
```

예상 파일 내용:

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,food,12000,lunch updated,meal
2024-01-12,income,salary,50000,allowance,
```

예상 완료 메시지는 `[완료] <출력 경로> (2건)`입니다.

기간 범위와 조건 누락도 검증할 수 있습니다.

```bash
python3 -m budget_app --data-dir "$DEMO" export --out "$DEMO/range.csv" --from 2024-01-01 --to 2024-01-31
python3 -m budget_app --data-dir "$DEMO" export --out "$DEMO/invalid.csv"
echo $?
```

**확인:** 월 또는 시작일과 종료일을 함께 지정해야 합니다. 기간 조건이 없으면 오류 코드 1을 반환합니다.

## 11. CSV 가져오기 (import)

새 데이터 폴더에서 내보낸 CSV를 다시 가져옵니다. 기존 폴더에 반복해서 가져오면 같은 내용에도 새 ID가 발급되어 별도 거래로 추가되므로 분리합니다.

```bash
IMPORT_DEMO=$(mktemp -d)
python3 -m budget_app --data-dir "$IMPORT_DEMO" import --from "$DEMO/export.csv"
python3 -m budget_app --data-dir "$IMPORT_DEMO" list
python3 -m budget_app --data-dir "$IMPORT_DEMO" summary --month 2024-01
```

예상 출력:

```text
[완료] imported=2, skipped=0
```

월별 요약:

```text
총 수입: 50000원
총 지출: 12000원
잔액: 38000원
지출 TOP 5
1) food 12000원
```

**확인:** 두 거래의 내용이 복원되며 ID는 새로 발급됩니다. 예산은 거래 CSV 스키마에 포함되지 않으므로 가져오지 않습니다.

### 11-1. 잘못된 CSV 전체 취소

첫 행은 정상, 두 번째 행은 0원인 잘못된 CSV를 만듭니다.

```bash
cat > "$IMPORT_DEMO/bad.csv" <<'CSV'
date,type,category,amount,memo,tags
2024-01-20,expense,food,1000,valid,meal
2024-01-21,expense,food,0,invalid,meal
CSV
cp "$IMPORT_DEMO/transactions.jsonl" "$IMPORT_DEMO/before-import.jsonl"
python3 -m budget_app --data-dir "$IMPORT_DEMO" import --from "$IMPORT_DEMO/bad.csv"
echo $?
cmp "$IMPORT_DEMO/before-import.jsonl" "$IMPORT_DEMO/transactions.jsonl"
python3 -m budget_app --data-dir "$IMPORT_DEMO" list
```

**확인:** 오류 메시지에 CSV 파일 경로와 3행 부근이라는 위치가 표시되고 종료 코드 1을 반환합니다. cmp에서 차이가 없고 목록이 여전히 두 건이면, 정상 첫 행까지 반영되지 않았다는 의미입니다.

## 12. 추가 오류 처리 및 종료 코드 검증

```bash
python3 -m budget_app --data-dir "$DEMO" list --limit 0
echo $?
python3 -m budget_app --data-dir "$DEMO" search --from 2024-02-01 --to 2024-01-01
echo $?
```

| 종료 코드 | 의미 |
|---|---|
| 0 | 정상 수행 및 도움말 |
| 1 | 입력 검증, 거래 미존재, 파일 오류 등 명령 수행 실패 |
| 2 | 잘못된 CLI 문법 또는 옵션 값 |

예상 가능한 오류는 스택트레이스 대신 원인과 해결 힌트를 출력합니다.

### 손상된 JSONL 검사 (선택 시연)

기존 데이터를 훼손하지 않도록 별도의 폴더에 손상 데이터를 만듭니다.

```bash
BROKEN_DEMO=$(mktemp -d)
python3 -m budget_app --data-dir "$BROKEN_DEMO" category list
printf '%s\n' '{broken' > "$BROKEN_DEMO/transactions.jsonl"
python3 -m budget_app --data-dir "$BROKEN_DEMO" list
echo $?
```

**확인:** 거래 파일명과 1번째 줄이라는 위치, 데이터 형식 점검 힌트 및 종료 코드 1이 표시됩니다.

## 13. 데이터 저장 구조와 CSV 규격

기본 저장 위치는 실행 디렉터리의 `./data`이며 `--data-dir`로 변경합니다. JSONL은 한 줄마다 독립 JSON 객체를 저장합니다.

| 파일 | 내용 예시 |
|---|---|
| transactions.jsonl | `{"id":"TX-...","type":"expense","date":"2024-01-15","amount":15000,"category":"food","memo":"lunch","tags":["meal"]}` |
| categories.jsonl | `{"name":"food"}` |
| budgets.jsonl | `{"month":"2024-01","amount":20000}` |

CSV는 UTF-8, 헤더 포함 형식입니다.

| 열 | 필수 | 규칙 |
|---|---|---|
| date | Y | YYYY-MM-DD |
| type | Y | income / expense |
| category | Y | 등록된 카테고리 |
| amount | Y | 양의 정수 |
| memo | N | 문자열 |
| tags | N | 쉼표 구분 문자열 (예: `"meal,work"`) |

## 14. 구현 구조와 학습 포인트

| 파일 | 역할 |
|---|---|
| budget_app/__main__.py | 패키지 실행 및 종료 코드 전달 |
| budget_app/cli.py | argparse 명령 해석, 입출력, 예외 처리 데코레이터 |
| budget_app/models.py | dataclass 모델, UUID, 날짜·금액·태그 검증 |
| budget_app/service.py | 거래·카테고리 업무 규칙, 검색, 집계 |
| budget_app/repository.py | JSONL 스트리밍, 영구 저장, 원자적 파일 교체 |
| budget_app/csv_io.py | CSV 검증과 가져오기·내보내기 |

- JSONL을 선택한 이유: CSV도 행 단위 처리와 추가가 가능하지만, JSONL은 태그 배열과 이름이 있는 필드를 직접 표현합니다. CSV는 고정 스키마에 적합하고 스프레드시트 호환성이 높으며 단순 데이터에서 저장 크기가 더 작을 수 있어 교환 포맷으로 사용했습니다.
- 제너레이터: `_read_jsonl()`에서 한 줄씩 변환하고 yield합니다. 전체 순회가 필요해도 모든 거래 객체를 메모리에 유지하지 않습니다.
- 대용량 처리: N건 중 K건 목록 조회는 일반적으로 O(N log K) 시간 및 O(K) 후보 메모리를 사용합니다. 검색은 조건에 맞는 거래의 임시 SQLite 기록 및 정렬 비용이 추가됩니다. 집계는 전체 순회와 카테고리별 합계 저장, 수정·삭제 및 일괄 가져오기는 전체 파일 재작성 비용이 발생합니다. 10만 건에서 JSON 디코딩·디스크 I/O·정렬·출력 병목을 측정하고, 필요시 지속 인덱스나 월별 파일 분할을 검토할 수 있습니다. 이는 복잡도에 근거한 분석이며 실측 성능 수치는 아닙니다.
- 원자적 교체: 완성된 임시 파일을 원본 경로로 교체하며, 교체 전 오류가 발생하면 원본을 보존합니다. 동시 수정과 정전 내구성까지 보장하는 것은 아닙니다.
- 데코레이터 및 타입 힌트: `handle_command_errors`가 명령 실행 예외를 한 곳에서 처리하며, 타입 힌트가 메서드의 인자와 반환값 계약을 명확히 표현합니다.