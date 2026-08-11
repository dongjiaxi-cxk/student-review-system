# -*- coding: utf-8 -*-
"""
============================================================
接口自动化测试 — 认证模块
模块：认证模块（Auth）
接口数：4 个（注册、登录、获取个人信息、修改个人信息）
基础路径：/api/auth
============================================================
"""

import pytest
import requests
import time

BASE_URL = "http://localhost:8000"

# 生成唯一用户名，避免重复注册冲突
UNIQUE_USERNAME = f"autotest_{int(time.time())}"


# ==============================================================
# 注册接口测试
# ==============================================================

class TestRegister:
    """POST /api/auth/register — 用户注册"""

    def test_register_success(self):
        """
        ============================================================
        编号：AUTH-001
        模块：认证模块
        接口：POST /api/auth/register
        前置条件：无
        测试步骤：
          1. 发送注册请求，传入新的用户名和密码
          2. 检查响应状态码是否为 200
          3. 检查返回的用户信息是否包含 username 和 role
        预期结果：状态码 200，返回用户对象，role 默认为 student
        测试数据：username=唯一时间戳用户名, password="test123456"
        优先级：P0
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "username": UNIQUE_USERNAME,
            "password": "test123456",
            "email": f"{UNIQUE_USERNAME}@test.com"
        })
        assert response.status_code == 200, f"注册失败: {response.text}"
        data = response.json()
        assert data["username"] == UNIQUE_USERNAME
        assert data["role"] == "student"
        assert data["status"] == 1

    def test_register_duplicate_username(self):
        """
        ============================================================
        编号：AUTH-002
        模块：认证模块
        接口：POST /api/auth/register
        前置条件：用户名 "admin" 已存在于种子数据中
        测试步骤：
          1. 发送注册请求，使用已存在的用户名 "admin"
          2. 检查响应状态码是否为 400
          3. 检查错误信息是否包含 "用户名已存在"
        预期结果：状态码 400，返回 "用户名已存在" 错误提示
        测试数据：username="admin", password="test123456"
        优先级：P0
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "username": "admin",
            "password": "test123456"
        })
        assert response.status_code == 400
        assert "用户名已存在" in response.json()["detail"]

    def test_register_missing_username(self):
        """
        ============================================================
        编号：AUTH-003
        模块：认证模块
        接口：POST /api/auth/register
        前置条件：无
        测试步骤：
          1. 发送注册请求，缺少 username 字段
          2. 检查响应状态码是否为 422（参数校验失败）
        预期结果：状态码 422，FastAPI 自动参数校验失败
        测试数据：只传 password，不传 username
        优先级：P1
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "password": "test123456"
        })
        assert response.status_code == 422


# ==============================================================
# 登录接口测试
# ==============================================================

class TestLogin:
    """POST /api/auth/login — 用户登录"""

    def test_login_admin_success(self):
        """
        ============================================================
        编号：AUTH-004
        模块：认证模块
        接口：POST /api/auth/login
        前置条件：管理员账号 admin/admin123 已存在于种子数据中
        测试步骤：
          1. 发送登录请求，传入管理员用户名和密码
          2. 检查响应状态码是否为 200
          3. 检查返回值是否包含 access_token 和 user 信息
        预期结果：状态码 200，返回 JWT token 和用户信息
        测试数据：username="admin", password="admin123"
        优先级：P0
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "admin",
            "password": "admin123"
        })
        assert response.status_code == 200, f"管理员登录失败: {response.text}"
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["username"] == "admin"
        assert data["user"]["role"] == "admin"

    def test_login_student_success(self):
        """
        ============================================================
        编号：AUTH-005
        模块：认证模块
        接口：POST /api/auth/login
        前置条件：学生账号 student/123456 已存在于种子数据中
        测试步骤：
          1. 发送登录请求，传入学生用户名和密码
          2. 检查响应状态码是否为 200
          3. 检查返回值的用户角色是否为 student
        预期结果：状态码 200，返回 JWT token，role=student
        测试数据：username="student", password="123456"
        优先级：P0
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "student",
            "password": "123456"
        })
        assert response.status_code == 200, f"学生登录失败: {response.text}"
        data = response.json()
        assert "access_token" in data
        assert data["user"]["role"] == "student"

    def test_login_wrong_password(self):
        """
        ============================================================
        编号：AUTH-006
        模块：认证模块
        接口：POST /api/auth/login
        前置条件：用户 "admin" 存在，但密码错误
        测试步骤：
          1. 发送登录请求，使用正确的用户名和错误的密码
          2. 检查响应状态码是否为 401
          3. 检查错误信息是否包含 "用户名或密码错误"
        预期结果：状态码 401，返回认证错误提示
        测试数据：username="admin", password="wrong_password"
        优先级：P0
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "admin",
            "password": "wrong_password"
        })
        assert response.status_code == 401
        assert "用户名或密码错误" in response.json()["detail"]

    def test_login_nonexistent_user(self):
        """
        ============================================================
        编号：AUTH-007
        模块：认证模块
        接口：POST /api/auth/login
        前置条件：用户 "no_such_user_999" 不存在
        测试步骤：
          1. 发送登录请求，使用不存在的用户名
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，返回 "用户名或密码错误"
        测试数据：username="no_such_user_999", password="123456"
        优先级：P1
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "no_such_user_999",
            "password": "123456"
        })
        assert response.status_code == 401

    @pytest.mark.parametrize("username, password, desc", [
        ("", "123456", "空用户名"),
        ("admin", "", "空密码"),
        ("admin", "wrong_password", "密码错误"),
        ("no_such_user_999", "123456", "用户不存在"),
    ])
    def test_login_invalid_params(self, username, password, desc):
        """
        ============================================================
        编号：AUTH-011
        模块：认证模块
        接口：POST /api/auth/login
        前置条件：对同一登录接口，使用 4 组非法参数
        测试步骤：
          1. 传入不同组合的非法登录参数（数据驱动）
          2. 检查响应状态码是否为 401
        预期结果：所有非法参数组合均返回 401
        测试数据：见参数化列表（空用户名/空密码/错误密码/不存在用户）
        优先级：P1
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": username,
            "password": password
        })
        assert response.status_code == 401, \
            f"非法登录应返回401（场景：{desc}），实际: {response.status_code}"


# ==============================================================
# 获取个人信息接口测试
# ==============================================================

class TestGetMe:
    """GET /api/auth/me — 获取当前登录用户信息"""

    def test_get_me_with_token(self, student_headers):
        """
        ============================================================
        编号：AUTH-008
        模块：认证模块
        接口：GET /api/auth/me
        前置条件：学生已登录，持有有效 Bearer Token
        测试步骤：
          1. 携带 Authorization 头发送 GET 请求
          2. 检查响应状态码是否为 200
          3. 检查返回的用户名是否为 "student"
        预期结果：状态码 200，返回当前登录用户的完整信息
        测试数据：使用学生 Token
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/auth/me", headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "student"
        assert data["role"] == "student"

    def test_get_me_without_token(self):
        """
        ============================================================
        编号：AUTH-009
        模块：认证模块
        接口：GET /api/auth/me
        前置条件：不携带 Authorization 头
        测试步骤：
          1. 不携带 Token 直接发送 GET 请求
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，未授权错误
        测试数据：无
        优先级：P1
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/auth/me")
        assert response.status_code == 401

    def test_get_me_invalid_token(self):
        """
        ============================================================
        编号：AUTH-010
        模块：认证模块
        接口：GET /api/auth/me
        前置条件：携带伪造/无效的 Token
        测试步骤：
          1. 使用伪造的 Token 发送 GET 请求
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，无效认证凭据
        测试数据：Authorization: Bearer fake.token.here
        优先级：P1
        ============================================================
        """
        headers = {"Authorization": "Bearer fake.token.here"}
        response = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
        assert response.status_code == 401


# ==============================================================
# 修改个人信息接口测试
# ==============================================================

class TestUpdateProfile:
    """PUT /api/auth/profile — 修改个人信息"""

    def test_update_email(self, student_headers):
        """
        ============================================================
        编号：AUTH-011
        模块：认证模块
        接口：PUT /api/auth/profile
        前置条件：学生已登录，持有有效 Bearer Token
        测试步骤：
          1. 发送 PUT 请求，修改 email 字段
          2. 检查响应状态码是否为 200
          3. 检查返回的 email 是否已更新
        预期结果：状态码 200，email 字段已更新
        测试数据：email="updated_student@test.com"
        优先级：P1
        ============================================================
        """
        response = requests.put(f"{BASE_URL}/api/auth/profile", json={
            "email": "updated_student@test.com"
        }, headers=student_headers)
        assert response.status_code == 200
        assert response.json()["email"] == "updated_student@test.com"

    def test_update_password(self, student_headers):
        """
        ============================================================
        编号：AUTH-012
        模块：认证模块
        接口：PUT /api/auth/profile
        前置条件：学生已登录，持有有效 Bearer Token
        测试步骤：
          1. 发送 PUT 请求，修改密码
          2. 检查响应状态码是否为 200
          3. 使用新密码重新登录验证
          4. 恢复原密码（避免影响后续测试）
        预期结果：状态码 200，密码修改成功，新密码可以登录
        测试数据：password="newpass123" → 验证后恢复为 "123456"
        优先级：P1
        ============================================================
        """
        # 修改密码
        response = requests.put(f"{BASE_URL}/api/auth/profile", json={
            "password": "newpass123"
        }, headers=student_headers)
        assert response.status_code == 200

        # 用新密码登录验证
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "student",
            "password": "newpass123"
        })
        assert login_resp.status_code == 200

        # 恢复原密码（重要！避免影响后续测试）
        new_token = login_resp.json()["access_token"]
        requests.put(f"{BASE_URL}/api/auth/profile", json={
            "password": "123456"
        }, headers={"Authorization": f"Bearer {new_token}"})
