import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestTemplateAPI:

    async def test_create_template(self, client: AsyncClient, auth_headers: dict):
        from tests.conftest import BUILTIN_TEMPLATE_COLUMNS
        response = await client.post("/api/v1/templates", json={
            "name": "自定义模板",
            "description": "测试用",
            "columns_def": BUILTIN_TEMPLATE_COLUMNS,
        }, headers=auth_headers)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "自定义模板"
        assert len(data["columns_def"]) == 3
        assert data["is_builtin"] is False

    async def test_create_template_empty_columns(self, client: AsyncClient, auth_headers: dict):
        response = await client.post("/api/v1/templates", json={
            "name": "空列模板",
            "columns_def": [],
        }, headers=auth_headers)
        assert response.status_code == 422

    async def test_create_template_without_auth(self, client: AsyncClient):
        from tests.conftest import BUILTIN_TEMPLATE_COLUMNS
        response = await client.post("/api/v1/templates", json={
            "name": "未授权模板",
            "columns_def": BUILTIN_TEMPLATE_COLUMNS,
        })
        assert response.status_code == 401

    async def test_list_templates(self, client: AsyncClient, auth_headers: dict):
        from tests.conftest import BUILTIN_TEMPLATE_COLUMNS
        await client.post("/api/v1/templates", json={
            "name": "列表测试模板",
            "columns_def": BUILTIN_TEMPLATE_COLUMNS,
        }, headers=auth_headers)

        response = await client.get("/api/v1/templates", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert "total_pages" in data

    async def test_list_templates_pagination(self, client: AsyncClient, auth_headers: dict):
        from tests.conftest import BUILTIN_TEMPLATE_COLUMNS
        for i in range(5):
            await client.post("/api/v1/templates", json={
                f"name": f"分页测试模板_{i}",
                "columns_def": BUILTIN_TEMPLATE_COLUMNS,
            }, headers=auth_headers)

        response = await client.get(
            "/api/v1/templates?page=1&page_size=2",
            headers=auth_headers,
        )
        data = response.json()
        assert len(data["items"]) <= 2
        assert data["page_size"] == 2

    async def test_list_templates_keyword_search(self, client: AsyncClient, auth_headers: dict):
        from tests.conftest import BUILTIN_TEMPLATE_COLUMNS
        await client.post("/api/v1/templates", json={
            "name": "搜索目标模板",
            "columns_def": BUILTIN_TEMPLATE_COLUMNS,
        }, headers=auth_headers)
        await client.post("/api/v1/templates", json={
            "name": "其他模板",
            "columns_def": BUILTIN_TEMPLATE_COLUMNS,
        }, headers=auth_headers)

        response = await client.get(
            "/api/v1/templates?keyword=搜索目标",
            headers=auth_headers,
        )
        data = response.json()
        assert all("搜索目标" in item["name"] for item in data["items"])

    async def test_get_builtin_templates(self, client: AsyncClient, auth_headers: dict):
        response = await client.get("/api/v1/templates/builtin", headers=auth_headers)
        assert response.status_code == 200
        templates = response.json()
        assert len(templates) > 0
        assert all(t["is_builtin"] for t in templates)

    async def test_update_template(self, client: AsyncClient, auth_headers: dict):
        from tests.conftest import BUILTIN_TEMPLATE_COLUMNS
        create_resp = await client.post("/api/v1/templates", json={
            "name": "待更新模板",
            "columns_def": BUILTIN_TEMPLATE_COLUMNS,
        }, headers=auth_headers)
        template_id = create_resp.json()["id"]

        response = await client.put(f"/api/v1/templates/{template_id}", json={
            "name": "已更新名称",
            "description": "新描述",
        }, headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["name"] == "已更新名称"
        assert response.json()["description"] == "新描述"

    async def test_update_nonexistent_template(self, client: AsyncClient, auth_headers: dict):
        response = await client.put("/api/v1/templates/99999", json={
            "name": "不存在",
        }, headers=auth_headers)
        assert response.status_code == 404

    async def test_duplicate_template(self, client: AsyncClient, auth_headers: dict):
        from tests.conftest import BUILTIN_TEMPLATE_COLUMNS
        create_resp = await client.post("/api/v1/templates", json={
            "name": "原始模板",
            "columns_def": BUILTIN_TEMPLATE_COLUMNS,
        }, headers=auth_headers)
        template_id = create_resp.json()["id"]

        response = await client.post(
            f"/api/v1/templates/{template_id}/duplicate",
            headers=auth_headers,
        )
        assert response.status_code == 201
        assert "(副本)" in response.json()["name"]
        assert response.json()["is_builtin"] is False

    async def test_duplicate_builtin_template(self, client: AsyncClient, auth_headers: dict):
        builtin_resp = await client.get("/api/v1/templates/builtin", headers=auth_headers)
        builtin_id = builtin_resp.json()[0]["id"]

        response = await client.post(
            f"/api/v1/templates/{builtin_id}/duplicate",
            headers=auth_headers,
        )
        assert response.status_code == 201
        assert "(副本)" in response.json()["name"]
        assert response.json()["is_builtin"] is False

    async def test_delete_custom_template(self, client: AsyncClient, auth_headers: dict):
        from tests.conftest import BUILTIN_TEMPLATE_COLUMNS
        create_resp = await client.post("/api/v1/templates", json={
            "name": "可删除模板",
            "columns_def": BUILTIN_TEMPLATE_COLUMNS,
        }, headers=auth_headers)
        template_id = create_resp.json()["id"]

        response = await client.delete(
            f"/api/v1/templates/{template_id}",
            headers=auth_headers,
        )
        assert response.status_code == 204 or response.status_code == 200

    async def test_delete_builtin_template_forbidden(self, client: AsyncClient, auth_headers: dict):
        builtin_resp = await client.get("/api/v1/templates/builtin", headers=auth_headers)
        builtin_id = builtin_resp.json()[0]["id"]

        response = await client.delete(
            f"/api/v1/templates/{builtin_id}",
            headers=auth_headers,
        )
        assert response.status_code == 403

    async def test_delete_nonexistent_template(self, client: AsyncClient, auth_headers: dict):
        response = await client.delete(
            "/api/v1/templates/99999",
            headers=auth_headers,
        )
        assert response.status_code == 403

    async def test_get_single_template(self, client: AsyncClient, auth_headers: dict):
        from tests.conftest import BUILTIN_TEMPLATE_COLUMNS
        create_resp = await client.post("/api/v1/templates", json={
            "name": "获取单个模板",
            "columns_def": BUILTIN_TEMPLATE_COLUMNS,
        }, headers=auth_headers)
        template_id = create_resp.json()["id"]

        response = await client.get(f"/api/v1/templates/{template_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == template_id
        assert data["name"] == "获取单个模板"
        assert "columns_def" in data

    async def test_get_nonexistent_template(self, client: AsyncClient):
        response = await client.get("/api/v1/templates/99999")
        assert response.status_code == 404

    async def test_create_template_with_all_field_types(self, client: AsyncClient, auth_headers: dict):
        columns = [
            {"id": "c1", "name": "文本列", "field_type": "text", "required": True, "order": 0},
            {"id": "c2", "name": "多行文本", "field_type": "textarea", "required": False, "order": 1},
            {"id": "c3", "name": "下拉选择", "field_type": "select", "required": True,
             "options": ["A", "B"], "order": 2},
            {"id": "c4", "name": "日期", "field_type": "date", "required": False, "order": 3},
            {"id": "c5", "name": "数字", "field_type": "number", "required": False, "order": 4},
            {"id": "c6", "name": "富文本", "field_type": "rich_text", "required": False, "order": 5},
        ]
        response = await client.post("/api/v1/templates", json={
            "name": "全字段类型模板",
            "columns_def": columns,
        }, headers=auth_headers)
        assert response.status_code == 201
        field_types = [col["field_type"] for col in response.json()["columns_def"]]
        assert "text" in field_types
        assert "select" in field_types
        assert "date" in field_types
        assert "number" in field_types
