# -*- coding: utf-8 -*-
"""
============================================================
接口自动化测试 — 收藏模块
模块：收藏模块（Favorites）
接口数：4 个（收藏、取消收藏、收藏列表、检查是否已收藏）
基础路径：/api/favorites
权限说明：仅需登录，无需管理员权限
特殊说明：UNIQUE(user_id, question_id) 约束，不能重复收藏
============================================================
"""

import pytest
import requests

BASE_URL = "http://localhost:8000"

# 用于测试收藏的题目 ID（使用种子数据中的题目）
FAVORITE_QUESTION_ID = 5
# 用于测试取消收藏的题目 ID
UNFAVORITE_QUESTION_ID = 6


@pytest.fixture(scope="module", autouse=True)
def cleanup_favorites(student_headers):
    """
    用例内自清理：收藏模块测试结束后，兜底取消收藏测试用到的题目（5、6）。
    即使某个用例中途失败，也能保证测试数据不残留、可重复执行。
    """
    yield
    for question_id in (FAVORITE_QUESTION_ID, UNFAVORITE_QUESTION_ID):
        requests.delete(
            f"{BASE_URL}/api/favorites/{question_id}",
            headers=student_headers
        )


# ==============================================================
# 收藏题目
# ==============================================================

class TestFavoriteAdd:
    """POST /api/favorites/{question_id} — 收藏题目"""

    def test_favorite_question_success(self, student_headers):
        """
        ============================================================
        编号：FAV-001
        模块：收藏模块
        接口：POST /api/favorites/{question_id}
        前置条件：学生已登录；题目 ID=5 存在且未被该学生收藏
        测试步骤：
          1. 发送 POST 请求收藏题目 ID=5
          2. 检查响应状态码是否为 200
          3. 检查返回信息是否包含 "收藏成功"
        预期结果：状态码 200，收藏成功
        测试数据：question_id=5
        优先级：P0
        ============================================================
        """
        response = requests.post(
            f"{BASE_URL}/api/favorites/{FAVORITE_QUESTION_ID}",
            headers=student_headers
        )
        assert response.status_code == 200, f"收藏失败: {response.text}"
        assert "收藏成功" in response.json()["message"]

    def test_favorite_duplicate(self, student_headers):
        """
        ============================================================
        编号：FAV-002
        模块：收藏模块
        接口：POST /api/favorites/{question_id}
        前置条件：题目 ID=5 已被该学生收藏（FAV-001 中已收藏）
        测试步骤：
          1. 再次发送 POST 请求收藏同一题目
          2. 检查响应状态码是否为 400
          3. 检查错误信息是否包含 "已收藏"
        预期结果：状态码 400，返回 "已收藏该题目"
        测试数据：question_id=5（已收藏）
        优先级：P1
        ============================================================
        """
        response = requests.post(
            f"{BASE_URL}/api/favorites/{FAVORITE_QUESTION_ID}",
            headers=student_headers
        )
        assert response.status_code == 400
        assert "已收藏" in response.json()["detail"]

    def test_favorite_nonexistent_question(self, student_headers):
        """
        ============================================================
        编号：FAV-003
        模块：收藏模块
        接口：POST /api/favorites/{question_id}
        前置条件：题目 ID=99999 不存在
        测试步骤：
          1. 收藏不存在的题目
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "题目不存在"
        测试数据：question_id=99999
        优先级：P2
        ============================================================
        """
        response = requests.post(
            f"{BASE_URL}/api/favorites/99999",
            headers=student_headers
        )
        assert response.status_code == 404


# ==============================================================
# 获取收藏列表
# ==============================================================

class TestFavoriteList:
    """GET /api/favorites/ — 获取收藏列表"""

    def test_get_favorite_list(self, student_headers):
        """
        ============================================================
        编号：FAV-004
        模块：收藏模块
        接口：GET /api/favorites/
        前置条件：学生已登录；已收藏题目 ID=5
        测试步骤：
          1. 发送 GET 请求获取收藏列表
          2. 检查响应状态码是否为 200
          3. 检查返回列表是否包含题目 ID=5
        预期结果：状态码 200，收藏列表中包含已收藏的题目
        测试数据：使用学生 Token
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/favorites/", headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0, "收藏列表不应为空"
        question_ids = [q["id"] for q in data]
        assert FAVORITE_QUESTION_ID in question_ids, \
            f"收藏列表中应包含题目 {FAVORITE_QUESTION_ID}"


# ==============================================================
# 检查是否已收藏
# ==============================================================

class TestFavoriteCheck:
    """GET /api/favorites/check/{question_id} — 检查是否已收藏"""

    def test_check_is_favorite(self, student_headers):
        """
        ============================================================
        编号：FAV-005
        模块：收藏模块
        接口：GET /api/favorites/check/{question_id}
        前置条件：题目 ID=5 已被收藏
        测试步骤：
          1. 检查题目 ID=5 是否已收藏
          2. 检查响应状态码是否为 200
          3. 检查 is_favorite 是否为 true
        预期结果：状态码 200，is_favorite=true
        测试数据：question_id=5（已收藏）
        优先级：P0
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/favorites/check/{FAVORITE_QUESTION_ID}",
            headers=student_headers
        )
        assert response.status_code == 200
        assert response.json()["is_favorite"] is True

    def test_check_not_favorite(self, student_headers):
        """
        ============================================================
        编号：FAV-006
        模块：收藏模块
        接口：GET /api/favorites/check/{question_id}
        前置条件：题目 ID=3 未被收藏
        测试步骤：
          1. 检查题目 ID=3 是否已收藏
          2. 检查 is_favorite 是否为 false
        预期结果：状态码 200，is_favorite=false
        测试数据：question_id=3（未收藏）
        优先级：P0
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/favorites/check/3",
            headers=student_headers
        )
        assert response.status_code == 200
        assert response.json()["is_favorite"] is False


# ==============================================================
# 取消收藏
# ==============================================================

class TestFavoriteDelete:
    """DELETE /api/favorites/{question_id} — 取消收藏"""

    def test_unfavorite_question(self, student_headers):
        """
        ============================================================
        编号：FAV-007
        模块：收藏模块
        接口：DELETE /api/favorites/{question_id}
        前置条件：题目 ID=5 已被收藏
        测试步骤：
          1. 发送 DELETE 请求取消收藏
          2. 检查响应状态码是否为 200
          3. 检查返回信息是否包含 "取消收藏成功"
          4. 验证取消后 check 接口返回 false
        预期结果：状态码 200，取消收藏成功
        测试数据：question_id=5
        优先级：P1
        ============================================================
        """
        response = requests.delete(
            f"{BASE_URL}/api/favorites/{FAVORITE_QUESTION_ID}",
            headers=student_headers
        )
        assert response.status_code == 200
        assert "取消收藏成功" in response.json()["message"]

        # 验证取消成功
        check = requests.get(
            f"{BASE_URL}/api/favorites/check/{FAVORITE_QUESTION_ID}",
            headers=student_headers
        )
        assert check.json()["is_favorite"] is False

    def test_unfavorite_not_collected(self, student_headers):
        """
        ============================================================
        编号：FAV-008
        模块：收藏模块
        接口：DELETE /api/favorites/{question_id}
        前置条件：题目 ID=3 未被收藏
        测试步骤：
          1. 取消收藏一个未收藏的题目
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "未收藏该题目"
        测试数据：question_id=3（未收藏）
        优先级：P2
        ============================================================
        """
        response = requests.delete(
            f"{BASE_URL}/api/favorites/3",
            headers=student_headers
        )
        assert response.status_code == 404
        assert "未收藏" in response.json()["detail"]


# ==============================================================
# 鉴权测试（无 Token 访问）
# ==============================================================

class TestFavoriteAuth:
    """无 Token 访问收藏模块接口，应返回 401"""

    def test_get_favorites_without_token(self):
        """
        ============================================================
        编号：FAV-101
        模块：收藏模块
        接口：GET /api/favorites/
        前置条件：未携带 Authorization 头
        测试步骤：
          1. 发送 GET 请求获取收藏列表（不带 token）
          2. 检查响应状态码是否为 401
          3. 检查错误信息是否为未认证
        预期结果：状态码 401，未认证
        测试数据：无 token
        优先级：P1
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/favorites/")
        assert response.status_code == 401, f"无token应返回401, 实际: {response.status_code}"

    def test_add_favorite_without_token(self):
        """
        ============================================================
        编号：FAV-102
        模块：收藏模块
        接口：POST /api/favorites/{question_id}
        前置条件：未携带 Authorization 头
        测试步骤：
          1. 发送 POST 请求收藏题目 ID=5（不带 token）
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，未认证
        测试数据：question_id=5, 无 token
        优先级：P1
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/favorites/5")
        assert response.status_code == 401, f"无token应返回401, 实际: {response.status_code}"

    def test_unfavorite_without_token(self):
        """
        ============================================================
        编号：FAV-103
        模块：收藏模块
        接口：DELETE /api/favorites/{question_id}
        前置条件：未携带 Authorization 头
        测试步骤：
          1. 发送 DELETE 请求取消收藏题目 ID=5（不带 token）
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，未认证
        测试数据：question_id=5, 无 token
        优先级：P1
        ============================================================
        """
        response = requests.delete(f"{BASE_URL}/api/favorites/5")
        assert response.status_code == 401, f"无token应返回401, 实际: {response.status_code}"

    def test_check_favorite_without_token(self):
        """
        ============================================================
        编号：FAV-104
        模块：收藏模块
        接口：GET /api/favorites/check/{question_id}
        前置条件：未携带 Authorization 头
        测试步骤：
          1. 发送 GET 请求检查题目 ID=5 是否已收藏（不带 token）
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，未认证
        测试数据：question_id=5, 无 token
        优先级：P1
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/favorites/check/5")
        assert response.status_code == 401, f"无token应返回401, 实际: {response.status_code}"
