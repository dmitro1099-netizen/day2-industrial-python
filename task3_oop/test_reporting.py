from datetime import date
from decimal import Decimal
from pathlib import Path
import pytest
from reporting import (
    CsvFormatter,
    JsonFormatter,
    ReportWriter,
    Sale,
    export_report,
)
@pytest.fixture
def sales() -> list[Sale]:
    return [
        Sale(date(2026, 12, 7), "Книга", 2, Decimal("10.50")),
        Sale(date(2026, 12, 7), "Ручка", 3, Decimal("2.00")),
    ]
def test_sale_revenue(sales: list[Sale]) -> None:
    assert sales[0].revenue == Decimal("21.00")
def test_csv_formatter_includes_header_and_revenue(sales: list[Sale]) -> None:
    result = CsvFormatter().format(sales)
    assert "sold_on,product,quantity,unit_price,revenue" in result
    assert "2026-12-07,Книга,2,10.50,21.00" in result
def test_json_formatter_preserves_decimal_as_text(sales: list[Sale]) -> None:
    result = JsonFormatter().format(sales)
    assert '"unit_price": "10.50"' in result
    assert '"revenue": "21.00"' in result
def test_export_report_writes_file(
    tmp_path: Path,
    sales: list[Sale],
) -> None:
    destination = tmp_path / "sales.csv"
    export_report(sales, CsvFormatter(), destination)
    assert "Книга" in destination.read_text(encoding="utf-8")
def test_writer_must_be_used_inside_context(tmp_path: Path) -> None:
    writer = ReportWriter(tmp_path / "report.txt")
    with pytest.raises(RuntimeError, match="внутри with"):
        writer.write("текст")
def test_sale_rejects_zero_quantity() -> None:
    with pytest.raises(ValueError, match="Количество"):
        Sale(date(2026, 12, 7), "Книга", 0, Decimal("10.00"))