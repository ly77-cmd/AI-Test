import pytest
from io import BytesIO

from app.services.export_service import ExportService


class TestExportCSV:

    def test_export_to_csv_basic(self):
        data = [
            {"name": "用例1", "status": "通过"},
            {"name": "用例2", "status": "失败"},
        ]
        columns = [
            {"name": "用例名称", "field": "name"},
            {"name": "状态", "field": "status"},
        ]

        csv_content = ExportService.export_to_csv(data, columns)
        assert "用例名称,状态" in csv_content
        assert "用例1,通过" in csv_content
        assert "用例2,失败" in csv_content
        assert csv_content.startswith("\ufeff")

    def test_export_to_csv_empty_data(self):
        content = ExportService.export_to_csv([], [{"name": "列名", "field": "col"}])
        assert "\ufeff" in content
        assert "列名" in content

    def test_export_to_csv_special_characters(self):
        data = [{"desc": '包含"引号"和,逗号的内容'}]
        columns = [{"name": "描述", "field": "desc"}]
        content = ExportService.export_to_csv(data, columns)
        assert "描述" in content

    def test_export_to_csv_unicode_content(self):
        data = [{"title": "测试用例：登录功能验证 ✓"}]
        columns = [{"name": "标题", "field": "title"}]
        content = ExportService.export_to_csv(data, columns)
        assert "测试用例" in content


class TestExportExcel:

    @pytest.mark.asyncio
    async def test_export_to_excel_basic(self):
        data = [
            {"name": "测试", "value": 42},
            {"name": "测试2", "value": 100},
        ]
        columns = [
            {"name": "名称", "field": "name"},
            {"name": "值", "field": "value"},
        ]

        result = await ExportService.export_to_excel(data, columns)
        assert isinstance(result, BytesIO)
        assert result.tell() > 0

    @pytest.mark.asyncio
    async def test_export_to_excel_with_title(self):
        data = [{"key": "val"}]
        columns = [{"name": "键", "field": "key"}]

        result = await ExportService.export_to_excel(data, columns, title="报告标题")
        assert isinstance(result, BytesIO)

    @pytest.mark.asyncio
    async def test_export_to_excel_empty_data(self):
        result = await ExportService.export_to_excel([], [{"name": "列", "field": "c"}])
        assert isinstance(result, BytesIO)


class TestExportWord:

    @pytest.mark.asyncio
    async def test_export_to_word_basic(self):
        data = [
            {"title": "报告标题", "content": "这是内容"},
            {"title": "第二行", "content": "更多内容"},
        ]
        columns = [
            {"name": "标题", "field": "title"},
            {"name": "内容", "field": "content"},
        ]

        result = await ExportService.export_to_word(data, columns, title="测试报告")
        assert isinstance(result, BytesIO)

    @pytest.mark.asyncio
    async def test_export_to_word_without_title(self):
        data = [{"field1": "value1"}]
        columns = [{"name": "字段1", "field": "field1"}]
        result = await ExportService.export_to_word(data, columns)
        assert isinstance(result, BytesIO)

    @pytest.mark.asyncio
    async def test_export_to_word_empty_data(self):
        result = await ExportService.export_to_word([], [{"name": "列", "field": "c"}], title="空表")
        assert isinstance(result, BytesIO)


class TestExportHTML:

    def test_export_to_html_basic(self):
        data = [{"name": "A"}, {"name": "B"}]
        columns = [{"name": "名称", "field": "name"}]

        html = ExportService.export_to_html(data, columns)
        html_lower = html.lower()
        assert "<html>" in html_lower
        assert "</html>" in html_lower
        assert "<table>" in html_lower
        assert "</table>" in html_lower
        assert "A" in html
        assert "B" in html

    def test_export_to_html_with_title(self):
        data = [{"x": "1"}]
        columns = [{"name": "X", "field": "x"}]
        html = ExportService.export_to_html(data, columns, title="我的报告")
        assert "我的报告" in html

    def test_export_to_html_empty_data(self):
        html = ExportService.export_to_html([], [{"name": "列", "field": "c"}])
        assert "<table>" in html.lower()

    def test_export_to_html_has_style(self):
        html = ExportService.export_to_html([{"a": "b"}], [{"name": "A", "field": "a"}])
        assert "style" in html.lower()


class TestExportPDF:

    @pytest.mark.asyncio
    async def test_export_to_pdf_not_implemented(self):
        with pytest.raises(NotImplementedError):
            await ExportService.export_to_pdf("<html></html>")
