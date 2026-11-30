"""카테고리와 거래 관리 규칙."""

from collections.abc import Generator
from dataclasses import replace
from heapq import nlargest, nsmallest

from .models import (
    MonthlySummary, Transaction, new_transaction_id, validate_amount, validate_date, validate_month,
)
from .repository import JsonlStore


def recent_key(entry: tuple[int, Transaction]) -> tuple[str, int]:
    """거래 날짜와 기록 위치를 최신순 비교 기준으로 사용한다."""
    position, transaction = entry
    return transaction.date, position


def expense_key(entry: tuple[str, int]) -> tuple[int, str]:
    category, amount = entry
    return -amount, category


class CategoryService:
    def __init__(self, store: JsonlStore) -> None:
        self.store = store

    def list_categories(self) -> list[str]:
        return list(self.store.iter_categories())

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


class TransactionService:
    def __init__(self, store: JsonlStore) -> None:
        self.store = store

    def set_budget(self, month: str, amount: int) -> None:
        self.store.save_budget(validate_month(month), validate_amount(amount))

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

    def delete(self, transaction_id: str) -> None:
        def remove_record(transaction: Transaction) -> None:
            return None

        self.store.change_transaction(transaction_id, remove_record)

    def get_budget(self, month: str) -> int | None:
        return self.store.load_budgets().get(month)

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

    def _validate_category(self, category: str) -> None:
        if category not in self.store.iter_categories():
            raise ValueError(f"등록된 카테고리가 없습니다: {category!r}. category list로 확인하세요.")
