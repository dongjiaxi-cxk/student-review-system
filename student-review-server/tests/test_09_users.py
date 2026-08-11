# -*- coding: utf-8 -*-
"""
============================================================
接口自动化测试 — 用户管理模块
模块：用户管理模块（Users）
接口数：4 个（用户列表、修改用户、删除用户、禁用/启用用户）
基础路径：/api/users
权限说明：所有接口均需要管理员权限
============================================================
"""

import pytest
import requests
import time

BASE_URL = "http://localhost:8000"

# 测试过程中创建的用户名（用于删除测试）
test_username = f"delete_test_{int(time.time())}"
test_user_id = None


# ==============================================================
# 准备工作：创建测试用户
# ==============================================================

class TestUserSetup:
    """准备用户管理测试数据"""

    def test_create_user_for_delete_test(self):
        """
        ============================================================
        编号：USR-SETUP
        模块：用户管理模块（准备工作）
        接口：POST /api/auth/register（间接触发）
        前置条件：无
        测试步骤：
          1. 注册一个新用户，用于后续删除测试
          2. 记录用户 ID
        预期结果：新用户创建成功
        测试数据：username=delete_test_<时间戳>
        优先级：P0
        ============================================================
        """
        global test_user_id
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "username": test_username,
            "password": "test123456"
        })
        assert response.status_code == 200
        test_user_id = response.json()["id"]


# ==============================================================
# 获取用户列表
# ==============================================================

class TestUserList:
    """GET /api/users/ — 获取用户列表（管理员）"""

    def test_admin_get_user_list(self, admin_headers):
        """
        ============================================================
        编号：USR-001
        模块：用户管理模块
        接口：GET /api/users/
        前置条件：管理员已登录；系统中至少有 admin 和 student 两个用户
        测试步骤：
          1. 管理员发送 GET 请求获取用户列表
          2. 检查响应状态码是否为 200
          3. 检查返回列表长度是否 >= 2
          4. 检查每个用户是否包含 id、username、role
        预期结果：状态码 200，返回所有用户列表
        测试数据：使用管理员 Token
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/users/", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 2, f"用户数不足，实际: {len(data)}"
        usernames = [u["username"] for u in data]
        assert "admin" in usernames
        assert "student" in usernames

    def test_search_user_by_keyword(self, admin_headers):
        """
        ============================================================
        编号：USR-002
        模块：用户管理模块
        接口：GET /api/users/?keyword=admin
        前置条件：管理员已登录；存在用户名为 "admin" 的用户
        测试步骤：
          1. 管理员发送带 keyword 参数的 GET 请求
          2. 检查返回的用户列表中是否包含 "admin"
          3. 检查每个返回的用户名是否包含关键词
        预期结果：状态码 200，返回匹配关键词的用户
        测试数据：keyword="admin"
        优先级：P1
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/users/",
            params={"keyword": "admin"},
            headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0
        for user in data:
            assert "admin" in user["username"].lower()

    def test_student_get_user_list_forbidden(self, student_headers):
        """
        ============================================================
        编号：USR-003
        模块：用户管理模块
        接口：GET /api/users/
        前置条件：学生已登录（非管理员）
        测试步骤：
          1. 学生尝试获取用户列表
          2. 检查响应状态码是否为 403
        预期结果：状态码 403，需要管理员权限
        测试数据：使用学生 Token
        优先级：P1
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/users/", headers=student_headers)
        assert response.status_code == 403


# ==============================================================
# 修改用户信息（管理员）
# ==============================================================

class TestUserUpdate:
    """PUT /api/users/{user_id} — 修改用户信息（管理员）"""

    def test_admin_update_user(self, admin_headers):
        """
        ============================================================
        编号：USR-004
        模块：用户管理模块
        接口：PUT /api/users/{user_id}
        前置条件：管理员已登录；测试用户 test_user_id 存在
        测试步骤：
          1. 管理员修改测试用户的邮箱
          2. 检查响应状态码是否为 200
          3. 检查返回的邮箱是否已更新
        预期结果：状态码 200，用户邮箱已更新
        测试数据：email="admin_updated@test.com"
        优先级：P1
        ============================================================
        """
        global test_user_id
        if test_user_id is None:
            pytest.skip("前置条件不满足：未创建测试用户")

        response = requests.put(
            f"{BASE_URL}/api/users/{test_user_id}",
            json={"email": "admin_updated@test.com"},
            headers=admin_headers
        )
        assert response.status_code == 200
        assert response.json()["email"] == "admin_updated@test.com"

    def test_update_nonexistent_user(self, admin_headers):
        """
        ============================================================
        编号：USR-005
        模块：用户管理模块
        接口：PUT /api/users/{user_id}
        前置条件：用户 ID=99999 不存在
        测试步骤：
          1. 管理员尝试修改不存在的用户
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "用户不存在"
        测试数据：user_id=99999
        优先级：P2
        ============================================================
        """
        response = requests.put(f"{BASE_URL}/api/users/99999", json={
            "email": "nonexistent@test.com"
        }, headers=admin_headers)
        assert response.status_code == 404


# ==============================================================
# 禁用/启用用户（管理员）
# ==============================================================

class TestUserToggleStatus:
    """PUT /api/users/{user_id}/toggle-status — 禁用/启用用户（管理员）"""

    def test_toggle_user_status(self, admin_headers):
        """
        ============================================================
        编号：USR-006
        模块：用户管理模块
        接口：PUT /api/users/{user_id}/toggle-status
        前置条件：管理员已登录；测试用户 test_user_id 存在且状态为 1（启用）
        测试步骤：
          1. 管理员发送 toggle-status 请求禁用用户
          2. 检查响应状态码是否为 200
          3. 检查返回的用户状态是否变为 0（禁用）
          4. 再次调用恢复为启用状态
          5. 检查状态是否恢复为 1
        预期结果：状态码 200，用户状态在 0/1 之间切换
        测试数据：使用 test_user_id
        优先级：P1
        ============================================================
        """
        global test_user_id
        if test_user_id is None:
            pytest.skip("前置条件不满足：未创建测试用户")

        # 禁用用户
        response = requests.put(
            f"{BASE_URL}/api/users/{test_user_id}/toggle-status",
            headers=admin_headers
        )
        assert response.status_code == 200
        assert response.json()["status"] == 0, "用户应该被禁用（status=0）"

        # 恢复启用
        response2 = requests.put(
            f"{BASE_URL}/api/users/{test_user_id}/toggle-status",
            headers=admin_headers
        )
        assert response2.status_code == 200
        assert response2.json()["status"] == 1, "用户应该被重新启用（status=1）"


# ==============================================================
# 删除用户（管理员）
# ==============================================================

class TestUserDelete:
    """DELETE /api/users/{user_id} — 删除用户（管理员）"""

    def test_admin_delete_user(self, admin_headers):
        """
        ============================================================
        编号：USR-007
        模块：用户管理模块
        接口：DELETE /api/users/{user_id}
        前置条件：管理员已登录；测试用户 test_user_id 存在
        测试步骤：
          1. 管理员发送 DELETE 请求删除测试用户
          2. 检查响应状态码是否为 200
          3. 检查返回信息是否包含 "删除成功"
          4. 验证用户已被删除（GET 用户列表确认）
        预期结果：状态码 200，用户被删除
        测试数据：使用 test_user_id
        优先级：P1
        ============================================================
        """
        global test_user_id
        if test_user_id is None:
            pytest.skip("前置条件不满足：未创建测试用户")

        response = requests.delete(
            f"{BASE_URL}/api/users/{test_user_id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        assert "删除成功" in response.json()["message"]

        # 验证已删除
        list_resp = requests.get(f"{BASE_URL}/api/users/", headers=admin_headers)
        user_ids = [u["id"] for u in list_resp.json()]
        assert test_user_id not in user_ids, "已删除的用户不应出现在列表中"
        test_user_id = None

    def test_delete_nonexistent_user(self, admin_headers):
        """
        ============================================================
        编号：USR-008
        模块：用户管理模块
        接口：DELETE /api/users/{user_id}
        前置条件：用户 ID=99999 不存在
        测试步骤：
          1. 管理员尝试删除不存在的用户
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "用户不存在"
        测试数据：user_id=99999
        优先级：P2
        ============================================================
        """
        response = requests.delete(f"{BASE_URL}/api/users/99999", headers=admin_headers)
        assert response.status_code == 404
