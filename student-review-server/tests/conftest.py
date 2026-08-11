# -*- coding: utf-8 -*-
"""
============================================================
接口自动化测试 — 公共 Fixtures
============================================================
本文件提供所有测试模块共用的 fixtures：
  - BASE_URL: 后端服务地址
  - admin_token / student_token: JWT Token（session 级别，只登录一次）
  - admin_headers / student_headers: 带 Authorization 的请求头
============================================================
"""

import pytest
import requests

# ======================== 配置 ========================
BASE_URL = "http://localhost:8000"


# ======================== Token Fixtures ========================

@pytest.fixture(scope="session")
def admin_token():
    """
    管理员登录，返回 JWT Bearer Token。
    scope="session" 表示整个测试会话只登录一次，所有测试共享。
    """
    response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "username": "admin",
        "password": "admin123"
    })
    assert response.status_code == 200, f"管理员登录失败: {response.text}"
    return response.json()["access_token"]


@pytest.fixture(scope="session")
def student_token():
    """
    学生登录，返回 JWT Bearer Token。
    scope="session" 表示整个测试会话只登录一次，所有测试共享。
    """
    response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "username": "student",
        "password": "123456"
    })
    assert response.status_code == 200, f"学生登录失败: {response.text}"
    return response.json()["access_token"]


# ======================== Headers Fixtures ========================

@pytest.fixture(scope="session")
def admin_headers(admin_token):
    """管理员请求头，包含 Authorization: Bearer <token>"""
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture(scope="session")
def student_headers(student_token):
    """学生请求头，包含 Authorization: Bearer <token>"""
    return {"Authorization": f"Bearer {student_token}"}
