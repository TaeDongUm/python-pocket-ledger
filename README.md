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
- [x] 목록은 힙으로 필요한 건수만 유지하고 검색은 일치한 결과만 리스트에 담아 정렬
- [x] search에 --from, --to, --category, --type, --q, --tag 적용
- [x] 검색 조건을 동시에 적용하고 결과를 최신순 출력
- [x] 결과가 없을 때 안내 출력
- [x] 거래 파일 읽기는 제너레이터로 처리 (검색은 일치 결과 전체를 메모리에 보관하며 대용량 측정은 별도 필요)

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


## 1. 미션 소개 및 실행 준비

거래를 추가하고 조회하며, 수정·삭제하고, 월별 지출과 예산을 관리하는 프로그램입니다. 프로그램 종료 후에도 데이터가 유지되고, 저장 도중 오류가 발생해도 기존 거래를 보호하는 것이 핵심입니다.

중점을 둔 부분은 아래와 같습니다.
1. 데이터 영속성과 안정성
2. 효율적인 데이터(제너레이터, 힙)
3. 모듈 분리

### 기능 목록

| 기능 | 명령 | 하는 일 |
| --- | --- | --- |
| 카테고리 관리 | `category add/list/remove` | 분류 등록·조회·삭제 |
| 거래 추가 | `add` | 수입과 지출 기록 |
| 거래 목록 | `list` | 최신 거래 N건 조회 |
| 거래 검색 | `search` | 조건에 맞는 거래 검색 |
| 월별 요약 | `summary` | 수입·지출·잔액·지출 순위 계산 |
| 예산 관리 | `budget set` | 월별 예산 설정 및 초과 경고 |
| 거래 수정 | `update` | ID에 해당하는 거래 수정 |
| 거래 삭제 | `delete` | ID에 해당하는 거래 삭제 |
| CSV 가져오기 | `import` | 거래 일괄 추가 |
| CSV 내보내기 | `export` | 지정 기간의 거래를 CSV로 저장 |

**발표 순서:** 아래 2~12절은 기능별 실행 및 예상 출력입니다. 이후 기술 설명은 부록에서 확인할 수 있습니다.

### 실행 준비

```bash
git clone https://github.com/TaeDongUm/python-pocket-ledger.git
cd python-pocket-ledger
python3 -m budget_app --help
```

프로젝트 루트(README.md가 있는 폴더)에서 실행합니다. 시연용 데이터는 `./demo-data`에 저장하므로 평가자가 VS Code에서 파일을 바로 확인할 수 있습니다.

```bash
python3 -m budget_app --data-dir ./demo-data category list
ls -l ./demo-data
```

최초 실행 시 카테고리 목록과 함께 저장소 초기화가 이루어집니다.

```text
python-pocket-ledger/
├── budget_app/
├── demo-data/
│   ├── transactions.jsonl
│   ├── categories.jsonl
│   └── budgets.jsonl
└── README.md
```

```bash
cat ./demo-data/transactions.jsonl
cat ./demo-data/categories.jsonl
cat ./demo-data/budgets.jsonl
```

처음에는 거래와 예산 파일이 비어 있고 카테고리 파일에 기본 카테고리 5개가 저장됩니다. 새 시연을 시작하려면 기존 demo-data 폴더를 직접 삭제하고 위 명령을 다시 실행합니다. 기존 기록을 유지하려면 폴더를 삭제하지 않습니다. 새 시연에서는 실제 거래 ID도 다시 발급받습니다. `demo-data/`는 .gitignore에 추가하는 것을 권장합니다.

모든 명령에는 `--help`를 붙일 수 있고, 공통 옵션 `--data-dir`은 명령 앞에 둡니다.

### 시연에 대응하는 실제 코드

**호출 흐름:** __main__.py → main() → run_command() → JsonlStore.initialize() → run_category()

**`budget_app/cli.py` → `run_command` (초기화 및 category 분기 발췌)**

```python
@handle_command_errors
def run_command(args: argparse.Namespace) -> int:
    store = JsonlStore(args.data_dir)
    store.initialize()
    if args.command == "category":
        run_category(args, CategoryService(store))
        return 0
    # 이후 나머지 명령 분기 (생략)
```

**`budget_app/repository.py` → `JsonlStore.__init__`**

```python
def __init__(self, data_dir: str | Path) -> None:
    self.data_dir = Path(data_dir)
    self.transactions_path = self.data_dir / "transactions.jsonl"
    self.categories_path = self.data_dir / "categories.jsonl"
    self.budgets_path = self.data_dir / "budgets.jsonl"
```

**`budget_app/repository.py` → `initialize`**

```python
def initialize(self) -> None:
    """저장 폴더와 파일을 준비하고 기본 카테고리를 등록한다."""
    self.data_dir.mkdir(parents = True, exist_ok = True)

    for path in (self.transactions_path, self.budgets_path):
        try:
            path.touch(exist_ok=False)
        except FileExistsError:
            pass

    if not self.categories_path.exists():
        self.save_categories(DEFAULT_CATEGORIES, initialize=True)
```

**초보자 설명:**

- 명령을 구분하기 전에 저장소를 초기화하므로 category list로도 세 파일이 생성됩니다. --help는 argparse에서 먼저 종료하므로 저장소를 만들지 않습니다.
- 생성자는 경로만 설정합니다. mkdir과 touch는 실제 폴더·파일을 생성하며 기존 파일은 유지합니다.
- categories가 없을 때 기본값을 저장합니다.

## 2. 카테고리 관리 (category)

> 관련 기술 설명: 부록 A8.

**기능:** 거래를 분류할 카테고리를 등록하고 조회하거나 삭제합니다.

```bash
python3 -m budget_app --data-dir ./demo-data category list
python3 -m budget_app --data-dir ./demo-data category add
```

첫 번째 명령의 예상 출력:

```text
- food
- transport
- housing
- salary
- etc
```

두 번째 명령에서 `coffee`를 입력합니다.

```text
카테고리명: coffee
[저장 완료] category=coffee
```

추가된 카테고리를 조회한 뒤 삭제합니다.

```bash
python3 -m budget_app --data-dir ./demo-data category list
python3 -m budget_app --data-dir ./demo-data category remove --name coffee
```

```text
[삭제 완료] category=coffee
```

**확인:** 최초 실행 시 기본 카테고리가 자동 등록됩니다. 빈 이름이나 중복 등록은 차단하며, 거래에서 사용 중인 카테고리는 삭제할 수 없습니다. 카테고리는 별도의 JSONL 파일로 저장됩니다.

### 시연에 대응하는 실제 코드

**호출 흐름:** run_category() → CategoryService.list_categories() / add() / remove() → JsonlStore

**`budget_app/cli.py` → `run_category`**

```python
def run_category(args: argparse.Namespace, service: CategoryService) -> None:
    if args.category_command == "add":
        name = service.add(input("카테고리명: "))
        print(f"[저장 완료] category={name}")
    elif args.category_command == "remove":
        name = service.remove(args.name)
        print(f"[삭제 완료] category={name}")
    else:
        names = service.list_categories()
        if names:
            for name in names:
                print(f"- {name}")
        else:
            print("등록된 카테고리가 없습니다. category add로 추가하세요.")
```

**`budget_app/service.py` → `list_categories`**

```python
def list_categories(self) -> list[str]:
    return list(self.store.iter_categories())
```

**`budget_app/service.py` → `add`**

```python
def add(self, name: str) -> str:
    name = name.strip()
    if not name:
        raise ValueError("카테고리 이름을 입력하세요.")

    names = self.list_categories()
    if name in names:
        raise ValueError(f"이미 등록된 카테고리입니다: {name}")
    names.append(name)
    self.store.save_categories(names)
    return name
```

**`budget_app/service.py` → `remove`**

```python
def remove(self, name: str) -> str:
    name = name.strip()
    names = self.list_categories()
    if name not in names:
        raise ValueError(f"등록된 카테고리가 없습니다: {name!r}")
    for transaction in self.store.iter_tranactions():
        if transaction.category == name:
            raise ValueError(f"거래에서 사용 중인 카테고리입니다: {name}")

    remaining = []
    for existing in names:
        if existing != name:
            remaining.append(existing)
    self.store.save_categories(remaining)
    return name
```

**초보자 설명:**

- CLI에서 add, remove, list를 구분합니다.
- 카테고리 이름이 비어 있거나 중복이면 ValueError를 발생시킵니다.
- 삭제할 때 거래를 한 건씩 검사하고 사용 중이면 중단합니다.

## 3. 거래 추가 (add)

> 관련 기술 설명: 부록 A2, A3, A11.

**기능:** 날짜, 수입·지출 유형, 카테고리, 금액, 메모, 태그를 대화형으로 입력받아 저장합니다.

```bash
python3 -m budget_app --data-dir ./demo-data add
```

첫 번째 거래 A 입력 예시:

```text
날짜(YYYY-MM-DD): 2024-01-15
타입(income/expense): expense
카테고리: food
금액(양의 정수): 15000
메모(선택): lunch
태그(선택, 쉼표로 구분): meal
[저장 완료] id=TX-...
```

같은 명령을 두 번 더 실행해 B, C를 순서대로 등록합니다.

| 거래 | 날짜 | 유형 | 카테고리 | 금액 | 메모 | 태그 |
| --- | --- | --- | --- | ---: | --- | --- |
| A | 2024-01-15 | expense | food | 15000 | lunch | meal |
| B | 2024-01-10 | income | salary | 50000 | allowance | monthly |
| C | 2024-01-15 | expense | transport | 5000 | bus | commute |

이후 출력의 TX-A, TX-B, TX-C는 설명용 ID입니다. 실제로는 UUID 기반 ID가 발급됩니다. 수정·삭제에 사용할 A와 C의 실제 ID를 따로 기록합니다.

```bash
ID_A='<A의 실제 ID>'
ID_C='<C의 실제 ID>'
```

**확인:** 날짜, 유형, 양의 정수 금액 및 등록된 카테고리를 검증합니다. 검증에 성공한 거래는 JSONL 파일 끝에 추가되며 프로그램 종료 후에도 유지됩니다. `dataclass`, UUID, 직렬화가 적용됩니다.

### 시연에 대응하는 실제 코드

**호출 흐름:** run_add() → TransactionService.add() → Transaction.__post_init__() → append_transaction()

**`budget_app/cli.py` → `run_add`**

```python
def run_add(service: TransactionService) -> None:
    date = input("날짜(YYYY-MM-DD): ").strip()
    transaction_type = input("타입(income/expense): ").strip()
    category = input("카테고리: ").strip()
    amount_text = input("금액(양의 정수): ").strip()
    try:
        if not amount_text.isdecimal():
            raise ValueError
        amount = int(amount_text)
    except ValueError:
        raise ValueError("금액은 15000처럼 0보다 큰 정수로 입력하세요.") from None
    memo = input("메모(선택): ")
    tags = parse_tags(input("태그(선택, 쉼표로 구분): "))

    transaction = service.add(
        date=date,
        transaction_type=transaction_type,
        category=category,
        amount=amount,
        memo=memo,
        tags=tags,
    )
    print(f"[저장 완료] id={transaction.id}")
```

**`budget_app/models.py` → `Transaction`**

```python
@dataclass(frozen=True)
class Transaction:
    id: str
    type: str
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("거래 ID가 비어 있습니다.")

        if self.type not in ("income", "expense"):
            raise ValueError("거래 타입은 income 또는 expense여야 합니다.")
        validate_date(self.date)
        validate_amount(self.amount)

        if not isinstance(self.category, str) or not self.category.strip():
            raise ValueError("카테고리를 입력하세요.")

        if not isinstance(self.memo, str):
            raise ValueError("메모는 문자열이어야 합니다.")

        if not isinstance(self.tags, tuple) or any(
            not isinstance(tag, str) or not tag.strip() for tag in self.tags
        ):
            raise ValueError("태그는 비어 있지 않은 문자열의 묶응이어야 합니다.")
```

**`budget_app/service.py` → `add`**

```python
def add(
    self,
    *,
    date: str,
    transaction_type: str,
    category: str,
    amount: int,
    memo: str,
    tags: tuple[str, ...],
) -> Transaction:
    transaction = Transaction(
        id=new_transaction_id(),
        type=transaction_type,
        date=date,
        amount=amount,
        category=category,
        memo=memo,
        tags=tags,
    )
    self._validate_category(category)
    self.store.append_transaction(transaction)
    return transaction
```

**`budget_app/repository.py` → `append_transaction`**

```python
def append_transaction(self, transaction: Transaction) -> None:
    self._append_json(self.transactions_path, asdict(transaction))
```

**`budget_app/repository.py` → `_append_json`**

```python
@staticmethod
def _append_json(path: Path, record: dict[str, object]) -> None:
    line = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
    with path.open("a+b") as file:
        if file.seek(0, os.SEEK_END):
            file.seek(-1, os.SEEK_END)
            if file.read(1) != b"\n":
                line = b"\n" + line
        file.write(line)
```

**초보자 설명:**

- input()은 문자열을 반환하므로 금액은 int로 변환합니다.
- dataclass는 생성자를 제공하고 __post_init__에서 모델을 검증합니다. 서비스에서는 등록된 카테고리를 검증합니다.
- UUID로 거래를 식별하고 asdict → json.dumps → UTF-8 bytes → write 순서로 파일 끝에 추가합니다.

## 4. 거래 목록 (list)

> 관련 기술 설명: 부록 A4, A5.

**기능:** 최신 거래부터 지정한 건수만 조회합니다.

```bash
python3 -m budget_app --data-dir ./demo-data list --limit 2
python3 -m budget_app --data-dir ./demo-data list
```

첫 번째 명령의 예상 출력 (ID는 설명용):

```text
TX-C | 2024-01-15 | expense | transport | 5000 | bus
TX-A | 2024-01-15 | expense | food | 15000 | lunch
```

두 번째 명령은 세 건 모두 표시합니다. 기본 제한은 10건입니다.

**확인:** 거래 날짜가 최근인 순서로 출력됩니다. 같은 날짜라면 나중에 기록된 거래 C가 거래 A보다 먼저 표시됩니다. 파일을 순차적으로 읽고 `heapq.nlargest`로 필요한 건수만 선별합니다.

### 시연에 대응하는 실제 코드

**호출 흐름:** run_command() → list_recent() → iter_tranactions() → nlargest() → print_transactions()

**`budget_app/repository.py` → `iter_tranactions`**

```python
def iter_tranactions(self) -> Iterator[Transaction]:
    """거래 파일을 한 줄씩 읽어 Transaction 객체로 변환한다."""
    return _read_jsonl(self.transactions_path, _parse_transaction)
```

**`budget_app/repository.py` → `_read_jsonl`**

```python
def _read_jsonl(path: Path, parse: Callable[[dict[str, Any]], Record]) -> Iterator[Record]:
    # 줄별로 디코딩해 UTF-8이 깨진 경우에도 정확한 행 번호를 보여준다.
    with path.open("rb") as file:
        for line_number, raw_line in enumerate(file, start=1):
            try:
                line = raw_line.decode("utf-8")
                if not line.strip():
                    continue
                record = json.loads(line)
                if not isinstance(record, dict):
                    raise ValueError("각 행은 JSON 객체여야 합니다.")
                parsed = parse(record)
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(
                    f"{path.name} {line_number}번째 줄을 읽을 수 없습니다. "
                    "해당 줄의 UTF-8 인코딩, JSON 형식과 필드 값을 확인하세요."
                ) from exc
            yield parsed
```

**`budget_app/service.py` → `recent_key`**

```python
def recent_key(entry: tuple[int, Transaction]) -> tuple[str, int]:
    """거래 날짜와 기록 위치를 최신순 비교 기준으로 사용한다."""
    position, transaction = entry
    return transaction.date, position
```

**`budget_app/service.py` → `list_recent`**

```python
def list_recent(self, limit: int) -> list[Transaction]:
    if limit <= 0:
        raise ValueError("--limit은 양의 정수여야 합니다.")

    # 같은 거래 날짜에서는 파일 뒤쪽에 기록된 거래를 먼저 보여준다.
    numbered_transactions = enumerate(self.store.iter_tranactions())
    newest = nlargest(limit, numbered_transactions, key=recent_key)

    transactions = []
    for position, transaction in newest:
        transactions.append(transaction)
    return transactions
```

**초보자 설명:**

- yield는 거래를 한 건씩 반환합니다.
- enumerate는 기록 위치와 거래를 함께 제공합니다. recent_key는 날짜와 위치를 비교합니다.
- nlargest는 전체 데이터를 순회하지만 limit 건만 후보로 유지하므로 메모리 부담을 줄입니다.

## 5. 거래 검색 (search)

> 관련 기술 설명: 부록 A4, A6.

**기능:** 기간, 카테고리, 유형, 메모 또는 태그를 조합해 원하는 거래를 찾습니다.

```bash
python3 -m budget_app --data-dir ./demo-data search --type expense
python3 -m budget_app --data-dir ./demo-data search --from 2024-01-01 --to 2024-01-31 --category food --type expense --q LUNCH --tag meal
python3 -m budget_app --data-dir ./demo-data search --q nonexistent
```

첫 번째 명령은 지출 A와 C를 최신순(C, A)으로 표시합니다. 두 번째 명령의 예상 출력:

```text
TX-A | 2024-01-15 | expense | food | 15000 | lunch
```

세 번째 명령:

```text
검색 조건에 맞는 거래가 없습니다.
```

**확인:** 여러 조건이 동시에 적용되며, 메모는 대소문자를 무시한 부분 일치, 태그는 정확히 일치합니다. 검색 결과만 리스트에 담아 최신순으로 정렬하며 영구 저장 형식은 JSONL입니다. 일치 건수에 비례하여 메모리를 사용합니다.

### 시연에 대응하는 실제 코드

**호출 흐름:** run_command() → TransactionService.search() → print_transactions()

**`budget_app/service.py` → `search`**

```python
def search(
    self,
    *,
    start: str | None = None,
    end: str | None = None,
    category: str | None = None,
    transaction_type: str | None = None,
    query: str | None = None,
    tag: str | None = None,
) -> Generator[Transaction, None, None]:
    if start is not None:
        validate_date(start)
    if end is not None:
        validate_date(end)
    if start is not None and end is not None and start > end:
        raise ValueError("--from은 --to보다 늦을 수 없습니다.")

    keyword = query.casefold() if query is not None else None

    # 전체 파일을 한 줄씩 읽고 조건에 맞는 거래만 보관한다.
    results: list[tuple[int, Transaction]] = []
    for position, transaction in enumerate(self.store.iter_tranactions()):
        if start is not None and transaction.date < start:
            continue
        if end is not None and transaction.date > end:
            continue
        if category is not None and transaction.category != category:
            continue
        if transaction_type is not None and transaction.type != transaction_type:
            continue
        if keyword is not None and keyword not in transaction.memo.casefold():
            continue
        if tag is not None and tag not in transaction.tags:
            continue
        results.append((position, transaction))

    # 날짜가 같으면 파일에서 나중에 기록된 거래가 먼저 나온다.
    results.sort(key=recent_key, reverse=True)
    for position, transaction in results:
        yield transaction
```

**초보자 설명:**

- 날짜 범위를 검증하고 continue로 검색 조건을 만족하지 않는 거래를 건너뜁니다.
- casefold로 메모 대소문자를 무시하고, 태그는 튜플 안에서 정확히 일치하는지 검사합니다.
- 일치한 거래만 리스트에 추가하고 recent_key로 최신순 정렬합니다. SQLite는 사용하지 않습니다.

## 6. 월별 요약 (summary)

> 관련 기술 설명: 부록 A7.

**기능:** 특정 월의 총수입·총지출·잔액과 지출 상위 카테고리를 계산합니다.

```bash
python3 -m budget_app --data-dir ./demo-data summary --month 2024-01 --top 2
python3 -m budget_app --data-dir ./demo-data summary --month 2024-02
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

**확인:** 수입과 지출을 구분하여 합산하고 잔액과 카테고리별 지출 순위를 계산합니다. 제너레이터로 거래를 읽고 딕셔너리에 카테고리별 금액을 누적합니다. `--top` 기본값은 5입니다.

### 시연에 대응하는 실제 코드

**호출 흐름:** run_summary() → summarize_month() → MonthlySummary → 출력

**`budget_app/service.py` → `summarize_month`**

```python
def summarize_month(self, month: str, top: int) -> MonthlySummary | None:
    validate_month(month)
    if top <= 0:
        raise ValueError("--top은 양의 정수여야 합니다.")

    income = expenses = 0
    expenses_by_category: dict[str, int] = {}
    for transaction in self.store.iter_tranactions():
        if transaction.date[:7] != month:
            continue
        if transaction.type == "income":
            income += transaction.amount
        else:
            expenses += transaction.amount
            category = transaction.category
            expenses_by_category[category] = (
                expenses_by_category.get(category, 0) + transaction.amount
            )

    if income == 0 and expenses == 0:
        return None

    top_expenses = nsmallest(top, expenses_by_category.items(), key=expense_key)
    return MonthlySummary(income, expenses, top_expenses)
```

**`budget_app/service.py` → `expense_key`**

```python
def expense_key(entry: tuple[str, int]) -> tuple[int, str]:
    category, amount = entry
    return -amount, category
```

**`budget_app/models.py` → `MonthlySummary`**

```python
@dataclass(frozen=True)
class MonthlySummary:
    income: int
    expenses: int
    top_expenses: list[tuple[str, int]]

    @property
    def balance(self) -> int:
        return self.income - self.expenses
```

**초보자 설명:**

- date[:7]은 YYYY-MM을 가져옵니다.
- 카테고리를 딕셔너리 키로 사용하여 금액을 합산합니다.
- 음수 금액을 비교 키로 쓰면 nsmallest가 가장 큰 지출을 먼저 고릅니다.

## 7. 예산 설정 및 조회 (budget)

> 관련 기술 설명: 부록 A7.

**기능:** 월별 예산을 지정하고 월별 요약에서 사용률 및 초과 금액을 확인합니다.

```bash
python3 -m budget_app --data-dir ./demo-data budget set --month 2024-01 --amount 15000
python3 -m budget_app --data-dir ./demo-data summary --month 2024-01 --top 2
```

첫 번째 명령의 예상 출력:

```text
[저장 완료] 2024-01 예산 15000원
```

두 번째 명령의 예상 출력:

```text
총 수입: 50000원
총 지출: 20000원
잔액: 30000원
예산: 15000원 (사용률 133.3%)
[경고] 월 예산을 5000원 초과했습니다.
지출 TOP 2
1) food 15000원
2) transport 5000원
```

**확인:** 예산이 영구 저장되며 같은 월에 다시 설정하면 기존 값이 갱신됩니다. 사용률은 총지출 ÷ 예산 × 100입니다. 예산보다 많이 지출하면 차액과 함께 경고가 출력됩니다.

### 시연에 대응하는 실제 코드

**호출 흐름:** set_budget() → save_budget() → run_summary()에서 예산 조회 및 경고

**`budget_app/service.py` → `set_budget`**

```python
def set_budget(self, month: str, amount: int) -> None:
    self.store.save_budget(validate_month(month), validate_amount(amount))
```

**`budget_app/repository.py` → `save_budget`**

```python
def save_budget(self, month: str, amount: int) -> None:
    budgets = self.load_budgets()
    budgets[month] = amount
    self._replace_jsonl(
        self.budgets_path,
        ({"month": key, "amount": value} for key, value in budgets.items()),
    )
```

**`budget_app/cli.py` → `run_summary` (예산 관련 발췌)**

```python
    if budget is not None:
        expenses = summary.expenses if summary is not None else 0
        # 사용률을 0.1% 단위로 반올림한다.
        percent, decimal = divmod((expenses * 2000 + budget) // (2 * budget), 10)
        print(f"예산: {budget}원 (사용률 {percent}.{decimal}%)")
        if expenses > budget:
            print(f"[경고] 월 예산을 {expenses - budget}원 초과했습니다.")
```

**초보자 설명:**

- 월을 키로 사용하므로 같은 월이면 예산이 갱신됩니다.
- 사용률을 0.1% 단위로 반올림하고 지출이 예산보다 크면 초과액을 출력합니다.

## 8. 거래 수정 (update)

> 관련 기술 설명: 부록 A3, A9.

**기능:** 거래 ID를 사용해 지정한 필드만 변경합니다.

```bash
python3 -m budget_app --data-dir ./demo-data update --id "$ID_A" --amount 12000
python3 -m budget_app --data-dir ./demo-data search --category food
```

예상 출력:

```text
[수정 완료] id=TX-A
TX-A | 2024-01-15 | expense | food | 12000 | lunch
```

**확인:** 거래 A의 금액만 변경되며 ID와 나머지 필드는 유지됩니다. 날짜, 유형, 카테고리, 금액, 메모, 태그를 옵션으로 지정할 수 있습니다. 수정 결과를 검증하고 임시 파일에 전체 변경 결과를 기록한 뒤 원본을 교체합니다.

### 시연에 대응하는 실제 코드

**호출 흐름:** TransactionService.update() → replace() → JsonlStore.change_transaction()

**`budget_app/service.py` → `update`**

```python
def update(
    self,
    transaction_id: str,
    *,
    date: str | None = None,
    transaction_type: str | None = None,
    category: str | None = None,
    amount: int | None = None,
    memo: str | None = None,
    tags: tuple[str, ...] | None = None,
) -> None:
    fields = {
        "date": date, "type": transaction_type, "category": category,
        "amount": amount, "memo": memo, "tags": tags,
    }
    changes = {}
    for name, value in fields.items():
        if value is not None:
            changes[name] = value
    if not changes:
        raise ValueError("수정할 거래 필드를 하나 이상 지정하세요.")

    def update_record(transaction: Transaction) -> Transaction:
        updated = replace(transaction, **changes)
        self._validate_category(updated.category)
        return updated

    self.store.change_transaction(transaction_id, update_record)
```

**초보자 설명:**

- None은 입력하지 않은 옵션이라는 뜻입니다. changes에는 사용자가 지정한 값만 담습니다.
- frozen 거래 객체를 직접 변경하지 않고 replace로 새 객체를 생성하며 검증도 다시 수행합니다.
- 실제 파일 교체는 다음 삭제 시연의 공통 저장 코드에서 확인합니다.

## 9. 거래 삭제 (delete)

> 관련 기술 설명: 부록 A9.

**기능:** ID에 해당하는 거래를 삭제합니다.

```bash
python3 -m budget_app --data-dir ./demo-data delete --id "$ID_C"
python3 -m budget_app --data-dir ./demo-data list
```

예상 출력:

```text
[삭제 완료] id=TX-C
TX-A | 2024-01-15 | expense | food | 12000 | lunch
TX-B | 2024-01-10 | income | salary | 50000 | allowance
```

**확인:** 거래 C만 삭제되고 나머지 거래는 유지됩니다. 없는 ID는 오류로 처리합니다. 수정과 동일하게 임시 파일에 남은 거래를 기록하고 원본을 원자적으로 교체합니다.

### 시연에 대응하는 실제 코드

**호출 흐름:** TransactionService.delete() → change_transaction() → _replace_jsonl()

**`budget_app/service.py` → `delete`**

```python
def delete(self, transaction_id: str) -> None:
    def remove_record(transaction: Transaction) -> None:
        return None

    self.store.change_transaction(transaction_id, remove_record)
```

**`budget_app/repository.py` → `change_transaction`**

```python
def change_transaction(
    self, transaction_id: str, change: Callable[[Transaction], Transaction | None]
) -> None:
    def records() -> Iterator[dict[str, object]]:
        found = False
        for transaction in self.iter_tranactions():
            if transaction.id == transaction_id:
                if found:
                    raise ValueError(f"거래 ID가 중복되어 있습니다: {transaction_id}")
                found = True
                changed = change(transaction)
                if changed is not None:
                    yield asdict(changed)
            else:
                yield asdict(transaction)
        if not found:
            raise ValueError(f"해당 ID의 거래가 없습니다: {transaction_id}")

    self._replace_jsonl(self.transactions_path, records())
```

**`budget_app/repository.py` → `_replace_jsonl`**

```python
def _replace_jsonl(
    self, path: Path, records: Iterable[dict[str, object]], *, initialize: bool = False
) -> None:
    """완성된 JSONL 파일을 반영하고 임시 파일을 정리한다."""
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=self.data_dir, delete=False
    ) as file:
        temp_path = Path(file.name)
        try:
            for record in records:
                file.write(json.dumps(record, ensure_ascii=False) + "\n")
            file.close()
            if initialize:
                # 다른 실행에서 먼저 만든 파일이 있으면 그대로 사용한다.
                try:
                    os.link(temp_path, path)
                except FileExistsError:
                    pass
            else:
                os.replace(temp_path, path)
        finally:
            temp_path.unlink(missing_ok=True)
```

**초보자 설명:**

- 삭제 함수는 대상 거래에 대해 None을 반환합니다. 따라서 해당 행은 yield하지 않습니다.
- 수정 또는 삭제 대상을 제외한 모든 거래를 임시 파일에 기록합니다. ID가 없거나 중복이면 오류를 발생시킵니다.
- 기록이 모두 성공하면 os.replace로 원본을 교체하고 finally에서 임시 파일을 정리합니다.

## 10. CSV 가져오기 (import)

> 관련 기술 설명: 부록 A10, A11.

**기능:** CSV 파일의 여러 거래를 기존 가계부에 한꺼번에 추가합니다.

시연용 CSV를 생성합니다.

```bash
cat > "./demo-data/import.csv" <<'CSV'
date,type,category,amount,memo,tags
2024-01-20,expense,food,3000,snack,meal
2024-01-21,expense,transport,2000,subway,commute
CSV

python3 -m budget_app --data-dir ./demo-data import --from "./demo-data/import.csv"
python3 -m budget_app --data-dir ./demo-data list
```

예상 출력:

```text
[완료] imported=2, skipped=0
TX-... | 2024-01-21 | expense | transport | 2000 | subway
TX-... | 2024-01-20 | expense | food | 3000 | snack
TX-A | 2024-01-15 | expense | food | 12000 | lunch
TX-B | 2024-01-10 | income | salary | 50000 | allowance
```

**확인:** 기존 두 건에 새 거래 두 건이 추가됩니다. 가져온 거래에는 새로운 UUID가 부여됩니다. 한 행이라도 잘못되면 모든 추가를 취소하며, 기존 파일을 보존합니다. 동일한 CSV를 반복해서 가져오면 중복 등록될 수 있습니다.

### 시연에 대응하는 실제 코드

**호출 흐름:** import_csv() → CSV 행 검증 및 Transaction 생성 → append_transactions() → _replace_jsonl()

**`budget_app/csv_io.py` → `import_csv`**

```python
def import_csv(store: JsonlStore, source: Path) -> int:
    categories = set(store.iter_categories())
    count = 0
    with source.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)

        def transactions() -> Iterator[Transaction]:
            nonlocal count
            try:
                header = next(reader, [])
                if tuple(header[:4]) != CSV_FIELDS[:4] or header[4:] not in (
                    [], ["memo"], ["tags"], ["memo", "tags"]
                ):
                    raise ValueError("date,type,category,amount 헤더와 선택 열 memo,tags를 확인하세요.")
                for row in reader:
                    if not row:
                        continue
                    if len(row) != len(header):
                        raise ValueError("헤더와 데이터 열 개수가 다릅니다.")
                    fields = dict(zip(header, row))
                    category = fields["category"].strip()
                    if category not in categories:
                        raise ValueError(f"등록된 카테고리가 없습니다: {category!r}")
                    amount = fields["amount"].strip()
                    if not amount.isdecimal():
                        raise ValueError("금액은 양의 정수로 입력하세요.")
                    transaction = Transaction(
                        id=new_transaction_id(),
                        date=fields["date"].strip(),
                        type=fields["type"].strip(),
                        category=category,
                        amount=int(amount),
                        memo=fields.get("memo", ""),
                        tags=parse_tags(fields.get("tags", "")),
                    )
                    count += 1
                    yield transaction
            except (csv.Error, UnicodeError, ValueError) as exc:
                raise ValueError(f"{source} {max(1, reader.line_num)}행 부근: {exc}") from exc

        records = transactions()
        first = next(records, None)
        if first is not None:
            store.append_transactions(chain((first,), records))
    return count
```

**`budget_app/repository.py` → `append_transactions`**

```python
def append_transactions(self, transactions: Iterable[Transaction]) -> None:
    def records() -> Iterator[dict[str, object]]:
        # 기존 거래를 먼저 기록하고 새 거래를 뒤에 이어 쓴다.
        for transaction in self.iter_tranactions():
            yield asdict(transaction)
        for transaction in transactions:
            yield asdict(transaction)

    self._replace_jsonl(self.transactions_path, records())
```

**초보자 설명:**

- csv.reader로 한 행씩 읽으며 헤더와 값을 검사합니다.
- 각 행에서 UUID를 새로 발급하고 yield합니다.
- 기존 거래와 신규 거래 모두 임시 파일에 작성한 뒤 정상 완료 시 교체합니다.

## 11. CSV 내보내기 (export)

> 관련 기술 설명: 부록 A10.

**기능:** 지정한 월 또는 기간에 해당하는 거래를 CSV로 저장합니다.

```bash
python3 -m budget_app --data-dir ./demo-data export --out "./demo-data/export.csv" --month 2024-01
cat "./demo-data/export.csv"
python3 -m budget_app --data-dir ./demo-data export --out "./demo-data/range.csv" --from 2024-01-20 --to 2024-01-21
```

첫 번째 명령의 예상 출력:

```text
[완료] demo-data/export.csv (4건)
```

생성된 CSV 내용:

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,food,12000,lunch,meal
2024-01-10,income,salary,50000,allowance,monthly
2024-01-20,expense,food,3000,snack,meal
2024-01-21,expense,transport,2000,subway,commute
```

세 번째 명령은 1월 20~21일 거래 두 건만 내보냅니다.

**확인:** 날짜 조건에 맞는 거래만 CSV에 기록합니다. 원본 가계부 데이터는 변경되지 않습니다. UTF-8 및 헤더 포함 규격을 사용하며 파일 기록이 성공한 후 출력 경로를 교체합니다.

### 시연에 대응하는 실제 코드

**호출 흐름:** export_csv() → 기간 검증 → csv.writer → os.replace()

**`budget_app/csv_io.py` → `export_csv`**

```python
def export_csv(
    store: JsonlStore,
    destination: Path,
    *,
    month: str | None,
    start: str | None,
    end: str | None,
) -> int:
    if month is not None:
        validate_month(month)
        if start is not None or end is not None:
            raise ValueError("--month와 --from/--to는 둘 중 하나만 지정하세요.")
    elif start is None or end is None:
        raise ValueError("--month 또는 --from과 --to를 함께 지정하세요.")
    else:
        validate_date(start)
        validate_date(end)
        if start > end:
            raise ValueError("--from은 --to보다 늦을 수 없습니다.")

    if destination.resolve() in {
        path.resolve() for path in (store.transactions_path, store.categories_path, store.budgets_path)
    }:
        raise ValueError("가계부 저장 파일을 출력 경로로 사용할 수 없습니다.")

    count = 0
    temp_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=destination.parent, delete=False
        ) as file:
            temp_path = Path(file.name)
            writer = csv.writer(file)
            writer.writerow(CSV_FIELDS)
            for row in store.iter_tranactions():
                if month is not None and row.date[:7] != month:
                    continue
                if start is not None and end is not None and not start <= row.date <= end:
                    continue
                writer.writerow((row.date, row.type, row.category, row.amount, row.memo, ",".join(row.tags)))
                count += 1
        os.replace(temp_path, destination)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
    return count
```

**초보자 설명:**

- 월 또는 날짜 범위를 검사합니다.
- 조건을 만족한 거래만 CSV 필드 순서대로 씁니다. 태그는 쉼표로 연결합니다.
- 완성된 CSV를 출력 경로로 교체합니다.

## 12. 오류 처리 및 데이터 안전성 확인

> 관련 기술 설명: 부록 A9, A12.

**기능:** 잘못된 입력, 없는 데이터, 잘못된 CSV를 처리하고 오류의 원인과 해결 힌트를 보여줍니다.

### 사용 중 카테고리 삭제 및 없는 ID

```bash
python3 -m budget_app --data-dir ./demo-data category remove --name salary
python3 -m budget_app --data-dir ./demo-data delete --id not-found
```

예상 출력:

```text
[오류] 거래에서 사용 중인 카테고리입니다: salary
[힌트] category list로 등록된 카테고리를 확인하세요.
```

```text
[오류] 해당 ID의 거래가 없습니다: not-found
[힌트] 거래 ID를 확인하세요.
```

### CSV 전체 취소 검증

첫 행은 정상, 두 번째 행은 미등록 카테고리로 작성합니다.

```bash
cat > "./demo-data/invalid.csv" <<'CSV'
date,type,category,amount,memo,tags
2024-01-22,expense,food,1000,valid,meal
2024-01-23,expense,unknown,2000,invalid,
CSV

python3 -m budget_app --data-dir ./demo-data import --from "./demo-data/invalid.csv"
python3 -m budget_app --data-dir ./demo-data list
```

예상 출력:

```text
[오류] demo-data/invalid.csv 3행 부근: 등록된 카테고리가 없습니다: 'unknown'
[힌트] 가져오기 전체가 취소되었습니다. 입력 파일을 확인하세요.
```

목록에는 이전 네 건만 남습니다. 정상 행도 새로 저장되지 않습니다.

### 잘못된 옵션과 종료 코드

```bash
python3 -m budget_app --data-dir ./demo-data list --limit 0
echo $?
```

종료 코드는 2입니다. 정상 명령은 0, 실행 중 처리된 오류는 1을 반환합니다.

**확인:** 스택트레이스 대신 오류 원인과 해결 힌트가 출력됩니다. 수정·삭제·가져오기 중 실패하면 교체 이전의 기존 파일이 유지됩니다.

### 시연에 대응하는 실제 코드

**호출 흐름:** run_command() 실행 → 예외 발생 → handle_command_errors() → 오류/힌트/종료 코드

**`budget_app/cli.py` → `handle_command_errors`**

```python
def handle_command_errors(
    command: Callable[[argparse.Namespace], int],
) -> Callable[[argparse.Namespace], int]:
    @wraps(command)
    def wrapped(args: argparse.Namespace) -> int:
        try:
            return command(args)
        except OSError as exc:
            message = f"데이터 파일을 처리할 수 없습니다: {exc}"
            hint = "표시된 파일 경로와 읽기·쓰기 권한을 확인하세요."
        except ValueError as exc:
            message = str(exc)
            hint = VALIDATION_HINTS.get(args.command, "--help로 사용 방법을 확인하세요.")
        except EOFError:
            message = "필수 입력이 끝나기 전에 입력이 종료되었습니다."
            hint = "명령을 다시 실행하고 안내에 따라 입력하세요."
        except KeyboardInterrupt:
            message = "명령 실행이 중단되었습니다."
            hint = "작업을 계속하려면 명령을 다시 실행하세요."

        print(f"[오류] {message}", file=sys.stderr)
        print(f"[힌트] {hint}", file=sys.stderr)
        return 1

    return wrapped
```

**`budget_app/cli.py` → `LedgerArgumentParser.error`**

```python
def error(self, message: str) -> None:
    self.print_usage(sys.stderr)
    self.exit(2, f"[오류] {message}\n[힌트] --help로 사용 방법을 확인하세요.\n")
```

**`budget_app/__main__.py` → `프로그램 진입점`**

```python
"""python -m budget_app 실행 진입점"""

from .cli import main

if __name__=="__main__":
    raise SystemExit(main())
```

**초보자 설명:**

- 데코레이터는 기존 함수를 감싸서 여러 기능의 오류를 공통으로 처리합니다.
- @wraps는 원래 함수의 메타데이터를 유지합니다.
- 실행 중 오류는 1, argparse 옵션 오류는 2, 정상 실행은 0을 반환합니다.

### 구현 범위

필수 명령은 구현되었습니다. 보너스 과제 중 원자적 파일 교체가 적용되었습니다. 현재 소스에서 `backup`, `recurring`은 CLI에 이름만 등록되어 있으며 실행 기능은 아직 구현되지 않았습니다. 콘솔 출력은 구분자(`|`) 방식입니다.

---

# 기술 설명 및 평가 대비 부록

아래는 위 시연을 이해하기 위한 코드, 설계 근거, 트레이드오프입니다. 발표할 때 필요한 항목을 선택해 설명합니다. 코드는 프로젝트 소스 스냅샷에 근거하며 이해를 위한 축약 예시는 별도로 표시합니다.

## A1. 프로그램 구조

```mermaid
flowchart TD
    A[터미널 명령] --> B[__main__.py]
    B --> C[cli.py: 명령 해석 및 출력]
    C --> D[service.py: 업무 규칙]
    C --> E[csv_io.py: CSV 교환]
    D --> F[models.py: 데이터 및 검증]
    E --> F
    D --> G[repository.py: 파일 입출력]
    E --> G
    G --> H[(JSONL 파일 3개)]
```

| 파일 | 역할 |
| --- | --- |
| `__main__.py` | 패키지 실행 진입점, 종료 코드 전달 |
| `cli.py` | argparse, 대화형 입력, 명령 분기, 출력, 오류 처리 |
| `models.py` | Transaction, MonthlySummary, 날짜·금액 검증 |
| `service.py` | 거래·카테고리·예산 업무 규칙 |
| `repository.py` | JSONL 초기화·읽기·추가·원자적 재작성 |
| `csv_io.py` | CSV 스키마 검증 및 가져오기·내보내기 |

기능을 나누면 예를 들어 파일 저장소를 DB로 바꿀 때 CLI의 입력 방식까지 전부 고칠 필요가 줄어든다. Spring의 Controller–Service–Repository 계층과 유사한 책임 분리이다.

### A1.1 CLI 동작 원리

```python
# __main__.py
from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
```

`python -m budget_app`은 패키지 모듈 실행 방식이므로 해당 패키지의 `__main__.py`를 실행한다. `.cli`는 같은 패키지 내부 모듈을 의미한다.

```python
# cli.py (발췌)
commands = parser.add_subparsers(dest="command", required=True)
listing = commands.add_parser("list", help="거래 목록")
listing.add_argument(
    "--limit", type=positive_int, default=DEFAULT_LIST_LIMIT,
    metavar="N", help="표시할 최대 거래 건수 (기본값: %(default)s)",
)

def main(argv: Sequence[str] | None = None) -> int:
    return run_command(build_parser().parse_args(argv))
```

`argparse`는 표준 라이브러리의 명령 해석 도구이고 `ArgumentParser`는 명령의 규칙을 등록하고 해석하는 클래스다. `list`가 하위 명령이고 `--limit`은 이 명령에 속한 옵션이다. 파싱 결과 `args.command == "list"`, `args.limit == 3`이 되고 서비스 호출은 `run_command`가 담당한다. 파서는 거래 조회 자체를 수행하지 않는다.

## A2. 저장 형식: JSON, JSONL, CSV

### JSON

```json
[
  {"id": "A", "amount": 1000},
  {"id": "B", "amount": 2000}
]
```

이 파일 전체가 하나의 유효한 JSON 문서다. C를 추가하려면 닫는 `]` 앞에 쉼표와 객체를 배치해야 한다. 단순히 파일 끝에 객체를 붙이면 유효하지 않은 문서가 된다. 표준 `json.load()`는 일반적으로 전체 문서를 파싱한다. 스트리밍 파서로 읽을 수도 있지만 배열의 구문 구조를 따라가야 한다. 설정 파일, API 응답, 계층적 객체처럼 문서 전체가 의미를 가지는 곳에 적합하다.

### JSONL

```jsonl
{"id":"A","amount":1000}
{"id":"B","amount":2000}
{"id":"C","amount":3000}
```

각 줄이 독립된 JSON 값이며 바깥 배열 또는 줄 사이 쉼표가 없다. 따라서 C를 파일 끝에 추가하고, 각 줄을 독립적으로 `json.loads()` 할 수 있다. 전체 파일 자체는 한 개의 JSON 문서가 아니다. 거래 기록처럼 독립 데이터가 계속 추가되는 상황에 편리하다. 한 줄을 읽더라도 그 줄은 반드시 파싱해야 한다.

### CSV

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,food,15000,점심,"meal,work"
```

CSV도 레코드를 하나씩 읽을 수 있으며 `csv.reader`가 인용 필드와 줄바꿈 처리를 한다. 다만 일반 CSV 필드는 문자열로 해석된다. `15000`은 `int()`로, `meal,work`는 별도 분리 규칙으로 변환한다. CSV 내부에 줄바꿈이 있는 인용 필드는 한 레코드가 여러 물리적 줄에 걸칠 수 있다.

| 관점 | JSON | JSONL | CSV |
| --- | --- | --- | --- |
| 논리 단위 | 전체 문서 | 독립 JSON 값 | 표의 행 |
| 추가 | 배열 구문 관리 | 끝에 한 줄 추가 | 끝에 레코드 추가 |
| 일반 순차 처리 | 별도 스트리밍 파싱 가능 | 줄별 파싱 | CSV 레코드별 파싱 |
| 배열 | 직접 표현 | 직접 표현 | 별도 인코딩 규칙 필요 |
| 대표 활용 | 설정, API | 로그, 거래 기록 | 스프레드시트, 데이터 교환 |

JSONL을 영구 저장으로 선택한 이유는 한 건 단위의 추가와 검증, 배열 표현이 자연스럽기 때문이다. CSV는 외부 도구와 교환하기 좋아 입출력 형식으로 유지한다. JSONL이 언제나 더 빠르다는 뜻은 아니다. 데이터 크기, 파싱, 파일 접근 패턴에 따라 달라진다.

### 영구 저장 파일

기본 폴더 `./data` 또는 `--data-dir` 지정 경로에 생성된다.

| 파일 | 예시 한 줄 |
| --- | --- |
| `transactions.jsonl` | `{"id":"TX-...","type":"expense","date":"2024-01-15","amount":15000,"category":"food","memo":"점심","tags":["meal"]}` |
| `categories.jsonl` | `{"name":"food"}` |
| `budgets.jsonl` | `{"month":"2024-01","amount":15000}` |

## A3. 거래 추가: 데이터 클래스와 직렬화

### A3.1 dataclass의 역할

```python
@dataclass(frozen=True)
class Transaction:
    id: str
    type: str
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: tuple[str, ...] = ()
```

`@dataclass`는 필드 선언으로 `__init__`, `__repr__`, `__eq__` 등의 메서드를 기본 생성한다. 단순히 생성자 생략 외에도 데이터 구조의 계약을 명확히 하고 값 비교와 표현을 일관되게 사용할 수 있다. Java JPA의 `@Entity`는 DB 매핑을 위한 어노테이션이고 Python dataclass 자체는 DB 매핑 기능이 없다. Java record나 Lombok의 일부 기능과 더 가깝다.

`__post_init__()`은 dataclass가 생성한 `__init__()` 내부에서 호출하도록 구성하는 특별 메서드다. 그래서 생성 직후 필드 값을 검사할 수 있다.

```python
# models.py의 __post_init__ 일부
if self.type not in ("income", "expense"):
    raise ValueError("거래 타입은 income 또는 expense여야 합니다.")
validate_date(self.date)
validate_amount(self.amount)
```

타입 힌트는 정적 분석기와 개발자에게 기대 타입을 알려주지만 실행 중 입력을 자동 강제하지 않는다. 실제 검증은 별도 로직이 필요하다. `transaction: Transaction`은 transaction이라는 매개변수가 Transaction 타입일 것을 기대한다는 의미이며 객체를 새로 만드는 문법은 아니다.

### A3.2 frozen과 수정

```python
# 서비스 코드에서 수정되는 부분
updated = replace(transaction, **changes)
self._validate_category(updated.category)
```

`frozen=True`는 생성 후 일반적인 필드 재할당을 막아 거래 값이 의도치 않게 바뀌는 것을 줄인다. `replace()`는 같은 ID를 유지하면서 변경된 새 객체를 만들고, 생성 과정에서 검증도 다시 수행한다. 기존 객체는 참조가 남아 있으면 존재하며, 참조가 사라지면 메모리 해제 대상이 된다. frozen은 리스트 등 가변 객체 내부까지 보호하지는 않는다. Transaction의 태그는 tuple을 사용한다.

### A3.3 입력부터 파일까지

```mermaid
flowchart TD
    A[사용자 입력 문자열] --> B[Transaction 생성 및 검증]
    B --> C[asdict: Python 딕셔너리]
    C --> D[json.dumps: JSON 형식의 str]
    D --> E[encode UTF-8: bytes]
    E --> F[파일 write]
    F --> G[(JSONL 영구 저장)]
```

```python
# repository.py
    def append_transaction(self, transaction: Transaction) -> None:
        self._append_json(self.transactions_path, asdict(transaction))
```

```python
# _append_json의 핵심 (발췌)
line = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
with path.open("a+b") as file:
    # 실제 코드는 기존 파일 끝의 줄바꿈 여부도 확인한다.
    file.write(line)
```

| 단계 | 의미 |
| --- | --- |
| 문자열 입력 → 객체 | 업무 데이터 구성, 검증 |
| 객체 → 딕셔너리 | JSON 변환을 위한 구조 변환 |
| 딕셔너리 → JSON 문자열 | JSON 직렬화 |
| 문자열 → UTF-8 바이트 | 문자 인코딩 |
| 바이트 → 파일 | I/O 및 저장 |

직렬화는 데이터를 저장하거나 전달할 수 있는 표현으로 변환하는 과정이다. 넓게는 객체에서 외부 표현으로 바꾸는 전체를 가리키며, 좁게는 `json.dumps()`의 JSON 변환을 뜻한다. 파일 쓰기 자체는 I/O이다.

Python의 기본 JSON 인코더는 dict, list, str, int 등 지원 타입을 직렬화한다. 사용자 정의 Transaction 객체는 기본 지원하지 않는다. `asdict()`는 필드와 값을 표준 구조로 제공한다. 사용자 정의 `JSONEncoder`나 `default` 콜백을 쓰면 객체를 직접 넘길 수 있지만 내부적으로는 어떤 필드를 어떤 형식으로 표현할지 정의해야 한다. 객체를 곧바로 UTF-8로 인코딩할 수는 없다. UTF-8은 문자의 표현 규칙이지 객체 필드의 저장 규칙이 아니기 때문이다. 일반 문자열을 그대로 파일에 저장하는 것은 가능하며 JSON은 여러 필드의 의미를 복원할 수 있게 해주는 선택이다.

### A3.4 dump, dumps, loads, decode의 차이

```python
# 설명 예시
import json
record = {"amount": 15000, "memo": "점심"}
text = json.dumps(record, ensure_ascii=False)  # str 반환
with open("example.json", "w", encoding="utf-8") as f:
    json.dump(record, f, ensure_ascii=False)   # 텍스트 스트림에 기록
restored = json.loads(text)                   # dict 복원
```

`dumps`는 반환된 JSON 문자열을 로그, HTTP 전송, 줄바꿈 추가 등에 사용할 수 있다. `dump`는 파일과 같은 쓰기 스트림에 JSON을 기록한다. JSON 문자열도 Python의 `str`이며 내용이 JSON 문법에 맞는 문자열이라는 뜻이다.

```python
# repository.py 읽기 코드
line = raw_line.decode("utf-8")
record = json.loads(line)
```

`rb`로 읽으면 `raw_line`은 bytes다. `decode()`가 UTF-8 바이트를 Python 문자열로 복원하고, `loads()`가 문자열 속 JSON 구조를 딕셔너리 등 Python 값으로 변환한다. Python의 `json.loads()`는 지원되는 바이트 입력도 받지만, 여기서는 잘못된 UTF-8을 행 단위로 진단하기 위해 명시적으로 decode한다. `_parse_transaction()`에서 다시 Transaction을 생성하며 JSON 배열로 읽힌 tags는 tuple로 바꾼다.

## A4. 제너레이터: 파일 전체 읽기와 전체 적재의 차이

```python
# repository.py (오류 처리 생략한 발췌)
def _read_jsonl(path, parse):
    with path.open("rb") as file:
        for line_number, raw_line in enumerate(file, start=1):
            line = raw_line.decode("utf-8")
            if not line.strip():
                continue
            record = json.loads(line)
            parsed = parse(record)
            yield parsed
```

`yield`가 있는 함수를 호출하면 즉시 전체 본문을 실행하지 않고 제너레이터 객체를 얻는다. `next()` 또는 `for`가 다음 값을 요청하면 `yield`까지 실행하고 정지한다. 다음 요청 시 직전 위치부터 재개한다.

```python
# 이해용 예시
def numbers():
    for n in range(3):
        print("처리:", n)
        yield n

g = numbers()  # 아직 출력 없음
next(g)        # 처리: 0, 반환 0
next(g)        # 처리: 1, 반환 1
g.close()     # 남은 값을 읽지 않고 종료
```

파일 제너레이터도 한 줄마다 `json.loads()`를 새로 호출한다. `loads`가 계속 열려 있는 것이 아니다. `with`의 파일 핸들은 제너레이터가 멈춘 동안 열려 있고, 끝까지 소비하거나 `close()`로 종료해 `with`를 벗어나면 닫힌다. 무한히 보관하면 열린 자원을 차지할 수 있으므로 소비 수명을 관리한다.

```mermaid
flowchart TD
    A[다음 거래가 필요한 소비자] --> B[next 호출]
    B --> C[파일에서 다음 레코드 읽기]
    C --> D[파싱 및 Transaction 검증]
    D --> E[yield로 거래 반환 및 중단]
    E --> F{다음 거래 필요?}
    F -->|예| B
    F -->|아니오| G[완료 또는 close]
```

제너레이터는 조건에 맞는 데이터가 어느 줄에 있는지 자동으로 알아내지 못한다. 필요한 데이터 선별은 서비스가 한다. 파일을 처음부터 스캔해야 한다면 10만 건 모두 접근한다.

| 100,000건 처리 | 전체 리스트 | 제너레이터 + 소비자 |
| --- | --- | --- |
| 읽기 횟수 | 100,000건 | 전부 필요하면 100,000건 |
| 처리 시작 | 전체 적재 후 가능 | 첫 거래부터 가능 |
| 거래 객체 보유량 | 최대 100,000건 | 소비 방식에 따라 달라짐 |
| 메모리 | 일반적으로 O(N) | 합계만 유지하면 O(1), 힙 K건이면 O(K) |

`list(generator)`를 호출하면 제너레이터를 사용하더라도 전체 결과를 메모리에 적재한다. 읽기 버퍼와 현재 객체는 필요하므로 메모리가 0인 것도 아니다. 스트리밍은 데이터를 조금씩 전달하고 처리하는 방식이며, 제너레이터는 이를 구현하기 좋은 Python 언어 기능이다.

## A5. 거래 목록: 최신 N건과 힙

미션 요구: 날짜 최신순, 같은 날짜는 파일에 뒤늦게 기록된 거래 우선, `--limit` 기본 10건, 전체 적재 금지.

```python
# service.py (발췌)
def recent_key(entry: tuple[int, Transaction]) -> tuple[str, int]:
    position, transaction = entry
    return transaction.date, position

# list_recent 내부
numbered_transactions = enumerate(self.store.iter_tranactions())
newest = nlargest(limit, numbered_transactions, key=recent_key)

transactions = []
for position, transaction in newest:
    transactions.append(transaction)
return transactions
```

`enumerate()`는 (기록 위치, 거래) 쌍을 제공한다. `recent_key`는 (날짜, 기록 위치)를 비교 키로 반환한다. 날짜가 같으면 더 큰 기록 위치가 최신이다. YYYY-MM-DD가 검증되므로 문자열 날짜 순서는 실제 날짜 순서와 같다.

### 최소 힙 동작

힙은 루트에 최소값(최소 힙) 또는 최대값(최대 힙)이 위치하도록 하는 자료구조이다. 내부 배열 전체가 정렬된 것은 아니다. 크기 제한은 힙 자체의 규칙이 아니라 `nlargest()`가 최신 N건을 효율적으로 선택하기 위해 적용하는 전략이다.

3개의 큰 값만 유지하는 상황을 숫자로 단순화하면 다음과 같다.

| 입력 | 후보 (이해를 위해 정렬하여 표시) | 처리 |
| ---: | --- | --- |
| 10 | 10 | 추가 |
| 40 | 10, 40 | 추가 |
| 20 | 10, 20, 40 | 추가 |
| 50 | 20, 40, 50 | 후보 중 최소 10을 대체 |
| 30 | 30, 40, 50 | 후보 중 최소 20을 대체 |

마지막에 후보를 큰 순으로 정렬하여 50, 40, 30을 반환한다. 5건을 모두 읽었지만 후보는 3건만 남았다. 작은 값을 유지하려면 반대 전략을 쓴다. `nlargest`는 상황에 따라 최적화된 경로를 사용하지만, 작은 K에 대한 기본 전략은 이와 같다.

N개 거래, K개 후보에서 파일 순회와 힙 관리 비용은 일반적으로 O(N log K), 후보 메모리는 O(K)다. K=1이면 O(N), K가 N에 가까우면 메모리 절감 효과가 작다. 전체 데이터 리스트를 먼저 만들어야 할 필요는 없다. 다만 인덱스가 없는 JSONL이라 모든 날짜를 비교해야 한다.

## A6. 거래 검색: 제너레이터 + 리스트 정렬

검색은 기간, 카테고리, 유형, 메모, 태그 조건을 모두 만족하는 거래를 보여준다. 기존 임시 SQLite 방식은 제거했다. 파일 자체는 제너레이터로 한 줄씩 읽고, 조건을 통과한 결과만 리스트에 저장한 뒤 Python의 sort로 최신순 정렬한다.

```python
# service.py의 search 내부 (조건 검증 부분 생략)
# 전체 파일을 한 줄씩 읽고 조건에 맞는 거래만 보관한다.
results: list[tuple[int, Transaction]] = []
for position, transaction in enumerate(self.store.iter_tranactions()):
    if start is not None and transaction.date < start:
        continue
    if end is not None and transaction.date > end:
        continue
    if category is not None and transaction.category != category:
        continue
    if transaction_type is not None and transaction.type != transaction_type:
        continue
    if keyword is not None and keyword not in transaction.memo.casefold():
        continue
    if tag is not None and tag not in transaction.tags:
        continue
    results.append((position, transaction))

# 날짜가 같으면 파일에서 나중에 기록된 거래가 먼저 나온다.
results.sort(key=recent_key, reverse=True)
for position, transaction in results:
    yield transaction
```

```mermaid
flowchart TD
    A[(JSONL 거래 파일)] --> B[제너레이터로 한 건씩 읽기]
    B --> C{검색 조건 일치?}
    C -->|아니오| D[건너뛰기]
    C -->|예| E[결과 리스트에 추가]
    D --> F[다음 거래]
    E --> F
    F -->|파일 끝| G[sort로 최신순 정렬]
    F -->|남은 거래 있음| B
    G --> H[yield로 순서대로 반환]
```

`continue`는 현재 거래를 건너뛴다. 조건을 모두 통과한 거래만 append한다. `recent_key`는 목록 조회와 같은 비교 함수이고, reverse=True를 사용하여 큰 날짜와 위치부터 출력한다.

### 선택 이유와 한계

| 방식 | 장점 | 단점 |
| --- | --- | --- |
| 리스트 + sort (현재) | 코드가 단순하며 추가 직렬화와 DB 쓰기가 필요 없음 | 일치 결과 M건을 메모리에 보관 |
| 임시 SQLite (기존) | 디스크를 활용해 많은 결과를 정렬 가능 | DB 구성, 추가 직렬화 및 I/O 비용 |

전체 거래 수 N, 일치 건수 M일 때 최악 시간은 O(N + M log M), 추가 메모리는 O(M)이다. 검색 조건 없이 모두 일치하면 전체 거래를 메모리에 보관할 수 있다. 따라서 파일 읽기는 스트리밍이지만 검색 정렬 단계는 완전한 스트리밍이 아니다. 대규모 결과를 반드시 메모리 제한 내에서 정렬하려면 외부 정렬이나 디스크 기반 정렬이 필요하다. 목록은 제한 K건만 반환하므로 기존 힙 방식을 유지했다.

### 다른 설계: SQLite를 영구 저장소로 사용

```sql
-- 대안 설계 예시 (현재 구현 아님)
CREATE TABLE transactions (
  seq INTEGER PRIMARY KEY,
  id TEXT NOT NULL UNIQUE,
  date TEXT NOT NULL,
  type TEXT NOT NULL,
  category TEXT NOT NULL,
  amount INTEGER NOT NULL CHECK (amount > 0),
  memo TEXT NOT NULL DEFAULT ''
);
CREATE INDEX idx_date_seq ON transactions(date DESC, seq DESC);
SELECT * FROM transactions ORDER BY date DESC, seq DESC LIMIT 3;
```

인덱스를 이용하면 최신 3건부터 접근할 수 있어 매번 모든 행을 읽는 비용을 줄일 수 있다. 날짜 범위 검색, SQL 트랜잭션, 고유 제약도 이용할 수 있다. 태그의 정규화 테이블 설계나 JSON 필드 정책, 인덱스 쓰기 비용은 추가 고려한다. 이번 미션은 영구 저장 형식을 JSONL 또는 CSV로 제한하여 이 설계를 채택하지 않았다.

## A7. 월별 요약 및 예산 관리

```python
# service.py (발췌)
income = expenses = 0
expenses_by_category: dict[str, int] = {}
for transaction in self.store.iter_tranactions():
    if transaction.date[:7] != month:
        continue
    if transaction.type == "income":
        income += transaction.amount
    else:
        expenses += transaction.amount
        category = transaction.category
        expenses_by_category[category] = (
            expenses_by_category.get(category, 0) + transaction.amount
        )
```

`date[:7]`은 인덱스 0부터 6까지, 즉 날짜 문자열의 YYYY-MM을 가져온다. 날짜가 2024-01-15라면 2024-01이 된다.

딕셔너리는 카테고리 이름을 키, 해당 지출 합계를 값으로 매핑하므로 같은 카테고리의 합계를 쉽게 누적한다. 예를 들어 food 15,000원 다음 food 5,000원이 들어오면 기존 15,000원에 더해 20,000원으로 갱신한다. 키가 없으면 get의 기본값 0을 사용한다.

```python
def expense_key(entry: tuple[str, int]) -> tuple[int, str]:
    category, amount = entry
    return -amount, category

top_expenses = nsmallest(top, expenses_by_category.items(), key=expense_key)
```

금액에 음수를 붙이면 가장 큰 지출이 가장 작은 비교 키를 갖게 된다. 동률은 카테고리 이름의 오름차순으로 결정된다. 전체 거래는 순회하지만 합계 변수와 C개 카테고리의 딕셔너리만 유지한다. 메모리는 O(C), 거래 순회는 O(N)이다. 인덱스가 없기 때문에 10만 건일 때 파일 읽기 자체는 여전히 병목이다.

예산 파일은 월을 키로, 금액을 값으로 읽고 설정된 월의 기존 값을 덮어쓴 뒤 임시 파일로 전체 갱신한다. summary는 예산과 지출을 비교한다. 사용률 = 지출 / 예산 × 100이며, 실제 코드는 정수 연산으로 소수 첫째 자리까지 반올림한다. 같은 월의 예산 재설정은 허용하며 별도의 변경 이력은 저장하지 않는다.

## A8. 카테고리 관리

```python
# service.py (발췌)
for transaction in self.store.iter_tranactions():
    if transaction.category == name:
        raise ValueError(f"거래에서 사용 중인 카테고리입니다: {name}")
```

카테고리 목록은 일반적으로 작아서 리스트로 관리한다. 등록 시 이름의 공백과 중복을 검사한다. 삭제 시 해당 카테고리를 참조하는 거래가 하나라도 있으면 중단한다. 사용 중인 항목을 발견하면 즉시 오류를 발생시키므로 더 이상 읽을 필요가 없다. 참조 무결성을 지키기 위한 정책이다. 대체 카테고리 지정 기능은 구현하지 않았다.

## A9. 거래 수정·삭제: 임시 파일과 원자적 교체

기존 파일을 w 모드로 직접 열면 기존 내용이 잘린다. 수정하다가 저장 공간 부족, 권한 오류, 데이터 파싱 오류 등이 발생하면 일부만 기록된 파일이 남을 수 있다.

```python
# repository.py (설명용 발췌)
with NamedTemporaryFile(
    mode="w", encoding="utf-8", dir=self.data_dir, delete=False
) as file:
    temp_path = Path(file.name)
    try:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")
        file.close()
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)
```

```mermaid
flowchart TD
    A[(원본 A, B, C)] --> B[원본 순회 및 B 수정]
    B --> C[임시 파일에 A, B 수정본, C 모두 기록]
    C --> D{기록 및 검증 성공?}
    D -->|예| E[os.replace로 원본 경로 교체]
    D -->|아니오| F[임시 파일 제거]
    E --> G[(새 원본 A, B 수정본, C)]
    F --> H[(기존 원본 유지)]
```

변경된 거래만 임시 파일에 적는 것이 아니다. 수정 대상이면 수정된 객체를, 그 외에는 기존 객체를 기록하여 전체 변경 결과를 새 파일에 작성한다. 삭제는 해당 거래를 기록하지 않는다. 거래 ID가 없거나 중복이면 제너레이터가 오류를 발생시키므로 교체되지 않는다.

`os.replace(temp_path, path)`는 파일 시스템에서 대상 경로를 새 파일로 교체한다. 성공하면 임시 파일의 기존 이름은 사라지고 원본 경로가 새 내용을 가리킨다. 이전 파일에 열린 핸들이 없으면 옛 파일의 내용도 파일 시스템에서 회수될 수 있다. `path = temp_path`는 Python 변수만 바꾸므로 디스크의 원래 파일에는 영향을 주지 못한다.

### 실패와 성공의 의미

| 상황 | 결과 |
| --- | --- |
| 잘못된 수정 금액 | 검증 실패, 원본 유지 |
| 없는 ID | 원본 끝까지 찾아도 발견하지 못하면 오류, 원본 유지 |
| 손상된 JSONL 행 | 파일명과 줄 번호를 포함한 오류, 원본 유지 |
| 임시 파일 쓰기 또는 교체 실패 | OSError 처리, 정상적인 교체 전 실패라면 원본 유지 |
| 교체 성공 | 새 파일이 원본 경로에 위치 |

검증과 쓰기가 성공했다고 해서 전원 장애까지 견디거나 모든 업무 규칙의 정합성이 입증되는 것은 아니다. 실제 코드는 파일 close 후 교체하며, fsync를 통한 내구성 강화와 동시 실행 잠금은 별도로 구현되어 있지 않다.

### 트레이드오프

| 장점 | 비용 및 한계 |
| --- | --- |
| 변경 전 원본 보존 | 거래 전체 순회 및 재작성 O(N) |
| 정상적인 단일 파일 교체의 원자성 | 원본에 가까운 추가 디스크 공간 |
| 오류 시 임시 파일 정리 | 여러 프로세스가 수정하면 갱신 손실 가능 |
| 외부 DB 없이 구현 | 여러 파일에 걸친 트랜잭션을 보장하지 않음 |

대안으로 SQLite의 트랜잭션, append-only 이벤트 기록과 주기적 압축, 파일 잠금, fsync 및 백업을 고려할 수 있다. 특히 동시에 여러 사용자가 쓰는 서비스라면 데이터베이스 사용이 적합할 수 있다.

## A10. CSV 가져오기와 내보내기

### 고정 스키마

| 열 | 필수 | 규칙 |
| --- | --- | --- |
| date | Y | YYYY-MM-DD |
| type | Y | income / expense |
| category | Y | 등록된 카테고리 |
| amount | Y | 양의 정수 |
| memo | N | 문자열 |
| tags | N | 쉼표 구분 문자열 |

UTF-8, 헤더 포함. 가져오기는 UTF-8 BOM도 허용한다. 헤더는 필수 네 열 순서가 고정되고 뒤에 memo, tags가 선택적으로 온다. 내보내기는 항상 여섯 열을 기록한다.

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,food,15000,점심,"meal,work"
2024-01-16,expense,transport,5000,버스,commute
```

### import: 기존 거래에 새 거래 추가

```python
# repository.py
def append_transactions(self, transactions: Iterable[Transaction]) -> None:
    def records() -> Iterator[dict[str, object]]:
        for transaction in self.iter_tranactions():
            yield asdict(transaction)
        for transaction in transactions:
            yield asdict(transaction)

    self._replace_jsonl(self.transactions_path, records())
```

첫 번째 반복문은 기존 거래를 읽고, 두 번째 반복문은 CSV에서 가져온 거래를 이어서 읽는다. 기존 거래 + 가져오는 거래를 임시 JSONL 파일에 기록하고 모두 성공하면 교체한다. CSV 처리 중 오류가 하나라도 발생하면 임시 파일을 제거하므로 정상 처리했던 앞선 행도 반영하지 않는다. 이는 가져오기 연산 단위의 원자성이다.

예를 들어 기존 A, B가 있고 CSV의 C는 정상, D는 잘못된 카테고리라면 최종 파일은 A, B로 유지된다. 오류 위치는 CSV 파일과 행 번호 부근으로 표시한다. 부분 반영 정책은 현재 제공하지 않는다.

### export: 조건에 따라 CSV 생성

```python
# csv_io.py (발췌)
writer = csv.writer(file)
writer.writerow(CSV_FIELDS)
for row in store.iter_tranactions():
    if month is not None and row.date[:7] != month:
        continue
    if start is not None and end is not None and not start <= row.date <= end:
        continue
    writer.writerow((row.date, row.type, row.category, row.amount,
                     row.memo, ",".join(row.tags)))
```

export는 월 또는 시작일과 종료일 쌍 중 하나를 필수로 받는다. 전체 거래를 순회하며 일치하는 거래만 임시 CSV로 기록하고 완성 후 출력 경로로 교체한다. 원본 가계부 저장 파일 경로를 출력 위치로 지정하는 것은 방지한다. JSONL의 기록 순서로 출력하며 최신순 정렬을 요구하지 않는다.

## A11. UUID와 멱등성

```python
# models.py
def new_transaction_id() -> str:
    return f"TX-{uuid4().hex}"
```

UUID는 거래를 식별하는 값이다. uuid4는 무작위 값을 기반으로 하므로 충돌 확률이 매우 낮으나 수학적으로 0은 아니다. 수정 시 기존 ID를 유지하고, CSV에서 가져올 때는 새 ID를 발급한다.

멱등성이란 같은 요청을 반복했을 때 의도된 최종 상태가 한 번 수행한 것과 같은 성질이다. 새 UUID를 발급하는 것은 중복 요청을 막지 않는다. 동일 CSV를 두 번 가져오면 별개의 ID로 거래가 중복 추가되므로 현재 import는 멱등하지 않다.

| 명령 | 반복 요청의 결과 |
| --- | --- |
| list / search | 데이터 변경 없음 |
| budget set (동일 월·금액) | 최종 예산 상태 동일 |
| update (동일 ID·필드·값) | 대상 거래의 최종 값 동일 |
| delete (동일 ID) | 두 번째는 없는 ID 오류, 삭제된 상태 자체는 동일 |
| add / import | 새 거래 추가, 일반적으로 멱등하지 않음 |

중복 방지가 실제 요구라면 클라이언트 제공 요청 ID나 CSV 원본 레코드의 고유 식별자를 저장하고 중복 여부를 검증할 수 있다. 단순히 날짜와 금액이 같다고 중복 처리하면 실제로 같은 날 동일 금액을 쓴 두 거래까지 제거할 수 있으므로 정책을 정해야 한다.

## A12. 데코레이터와 오류 처리

```python
# cli.py (설명용 축약)
def handle_command_errors(command):
    @wraps(command)
    def wrapped(args):
        try:
            return command(args)
        except ValueError as exc:
            print(f"[오류] {exc}", file=sys.stderr)
            print("[힌트] 입력 조건을 확인하세요.", file=sys.stderr)
            return 1
    return wrapped

@handle_command_errors
def run_command(args):
    ...  # 실제 명령 실행
```

`@handle_command_errors`는 기존 run_command를 함수 인자로 받아 실행 전후에 공통 동작을 추가한 새로운 함수를 반환한다. 개념적으로 `run_command = handle_command_errors(run_command)`와 같다. Python 데코레이터와 Java 어노테이션은 문법이 비슷해 보이지만 Python에서는 함수나 클래스를 받아 변환하는 실행 가능한 기능이다.

`@wraps(command)`는 원본 함수의 이름, 문서 문자열, 어노테이션 등 메타데이터를 보존하고 `__wrapped__`로 원본 함수 접근을 가능하게 한다. 디버깅과 함수 정보 확인에 도움이 된다.

중앙 데코레이터는 여러 기능에 공통된 **예외의 표현과 종료 코드**에 집중한다. 날짜와 금액 검증은 모델, 카테고리 등록 여부는 서비스, CSV 컬럼 검사는 CSV 모듈에 남긴다. 모든 검증을 데코레이터 하나에 넣으면 명령별 조건이 뒤섞여 유지보수가 어려워진다.

실제 코드에서는 ValueError, OSError, EOFError, KeyboardInterrupt를 처리하며 명령별 힌트를 제공한다. argparse의 입력 오류 처리는 LedgerArgumentParser가 담당한다.

| 종료 코드 | 의미 |
| --- | --- |
| 0 | 정상 완료, 빈 검색 결과나 help 포함 |
| 1 | 실행 중 처리된 검증·파일·DB 등의 오류 |
| 2 | argparse 명령 및 옵션 사용 오류 |

오류 예시:

```text
[오류] 해당 ID의 거래가 없습니다: not-found
[힌트] 거래 ID를 확인하세요.
```

## A13. 기능에 따라 다른 데이터 처리 방식

| 기능 | 방식 | 선택 이유 |
| --- | --- | --- |
| add | 객체 + UUID + JSONL append | 원본 전체 재작성 없이 추가 |
| list | 제너레이터 + nlargest | 최신 K건만 메모리에 유지 |
| search | 제너레이터 + 리스트 + sort | 일치하는 모든 결과를 최신순 정렬 |
| summary | 제너레이터 + 딕셔너리 + nsmallest | 카테고리별 합계 누적 및 TOP N |
| category | 리스트 + for 반복문 + 임시 JSONL | 작은 목록 관리, 사용 중 삭제 차단 |
| budget | 월별 딕셔너리 + 임시 JSONL | 월 키로 예산 관리 |
| update/delete | 제너레이터 + 임시 JSONL + os.replace | 전체 변경 결과의 안전한 반영 |
| import | CSV reader + 제너레이터 + 임시 JSONL | 일괄 추가 실패 시 원본 보존 |
| export | 제너레이터 + CSV writer + 임시 CSV | 일치 거래 순차 기록 및 안전한 교체 |

## A14. 10만 건 규모에서 예상되는 병목과 개선 방안

N = 전체 거래 수, K = 목록 제한 건수, M = 검색 일치 건수, C = 지출 카테고리 수.

| 기능 | 예상 시간 비용 | 주요 메모리 / 디스크 비용 | 개선 방향 |
| --- | --- | --- | --- |
| add | 한 건 기록 + 카테고리 검사 | 한 거래 | 동시 쓰기 정책, 안정적 append |
| list | O(N log K) | O(K) 후보 | 영구 날짜 인덱스 |
| search | 전체 스캔 + M건 정렬 O(N + M log M) | O(M) 결과 리스트 | 외부 정렬 또는 영구 인덱스·페이지네이션 |
| summary | O(N) 스캔 + TOP 선정 | O(C) 집계 | 월별 파티션 또는 집계 캐시 |
| update/delete | O(N) 읽기·재작성 | O(N) 임시 디스크 | DB 트랜잭션 |
| import | O(N + 추가 건수) | 전체 새 파일 크기 | DB 일괄 트랜잭션 |
| export | O(N) 스캔 | 출력 CSV 크기 | 기간 인덱스 |

시간 복잡도는 알고리즘 구조에 대한 예상이며 실제 실행 시간과 메모리를 측정한 결과는 아니다. 검증하려면 같은 데이터 분포에서 1천, 1만, 10만 건을 생성해 각 명령에 걸린 시간을 time.perf_counter로, Python 할당 메모리를 tracemalloc으로 기록하고, 프로세스 RSS 및 임시 파일 크기도 비교한다. tracemalloc은 전체 프로세스 메모리와 동일하지 않다. 같은 조건에서 K와 검색 일치 비율을 바꾸어 반복 측정한다.

## A15. 평가 대비 핵심 질문과 답변

1. **왜 JSONL인가?** 독립 거래를 한 줄씩 추가하고 파싱하며 배열 태그도 자연스럽게 표현할 수 있어서다.
2. **제너레이터는 10만 건 중 필요한 데이터만 읽는가?** 조건이나 인덱스가 없다면 모두 읽는다. 한 번에 보유하는 객체 수와 처리 시작 시점을 개선한다.
3. **왜 목록은 힙이고 검색은 리스트 정렬인가?** 목록은 K건만 필요하지만 검색은 일치 결과 전체를 정렬해야 한다. 검색은 구현을 단순화한 대신 결과 수에 비례하는 메모리를 사용한다.
4. **왜 dict를 거쳐 저장하는가?** Transaction은 기본 JSON 인코더가 알지 못하는 객체이므로 외부 표현 규칙이 필요하다.
5. **왜 임시 파일에 전체 데이터를 쓰는가?** 교체 전까지 원본을 유지하면서 수정 결과를 완성하기 위해서다.
6. **import를 두 번 하면?** 새 ID가 매번 발급되어 중복될 수 있다. UUID와 멱등성은 서로 다른 개념이다.
7. **제일 큰 개선점은?** JSONL 전체 읽기·재작성 비용과 동시 쓰기 문제를 줄일 영구 인덱스 또는 DB 트랜잭션 도입이다.
8. **데코레이터가 검증을 모두 맡아야 하는가?** 공통 오류 처리만 맡기고 기능별 업무 규칙은 각 계층에 둔다.

## A16. 백엔드 개발자로서 가져갈 학습 주제

- 데이터 모델링 및 타입 계약: 객체, 불변성, 검증, 참조 무결성
- 저장 계층: 파일 형식, 문자 인코딩, 직렬화, 디스크 I/O, 버퍼링
- 자료구조 및 알고리즘: 딕셔너리, 힙, 복잡도, 스트리밍
- 데이터베이스: 페이지 캐시, B-tree 인덱스, SQL 정렬, 트랜잭션
- 데이터 정합성: 원자성, 내구성, 동시성, 멱등성
- 애플리케이션 구조: 책임 분리, 예외 경계, 데코레이터, 테스트 가능한 설계

이번 미션은 콘솔 프로그램이지만 실제 백엔드 서비스에서도 반복되는 데이터 저장 방식 선택, 오류 처리, 메모리 사용, 정합성 문제를 작은 규모에서 경험할 수 있는 과제다.


## 17. SQLite 제거 리팩토링 기록

1. 수정한 파일
| 파일 | 변경 내용 |
|---|---|
| `service.py` | SQLite 제거, 리스트 정렬 적용, lambda 및 반복문 단순화 |
| `models.py` | 태그 처리에 일반 반복문 적용 |
| `repository.py` | `chain()`을 반복문과 `yield`로 변경 |
| `cli.py` | SQLite 관련 예외 처리 제거 |
| `README.md` | 변경된 코드, 검색 방식, 성능 분석 반영 |


2. 최종 데이터 처리 방식
| 기능 | 사용 기술 |
|---|---|
| 거래 추가 | Dataclass + JSONL |
| 거래 목록 | 제너레이터 + 힙 |
| 거래 검색 | 제너레이터 + 리스트 + `sort()` |
| 월별 요약 | 제너레이터 + 딕셔너리 |
| 거래 수정·삭제 | 제너레이터 + 임시 파일 |
| CSV 가져오기 | 제너레이터 + 원자적 파일 교체 |
| 오류 처리 | 데코레이터 |