# -*- coding: utf-8 -*-
"""
============================================================
接口自动化测试 — 课程模块
模块：课程模块（Courses）
接口数：5 个（列表、详情、创建、修改、删除）
基础路径：/api/courses
权限说明：列表和详情仅需登录，创建/修改/删除需要管理员权限
============================================================
"""

import pytest
import requests
import time

BASE_URL = "http://localhost:8000"

# 测试过程中创建的课程 ID（用于后续修改、删除测试）
created_course_id = None


# ==============================================================
# 获取课程列表
# ==============================================================

class TestCourseList:
    """GET /api/courses/ — 获取课程列表"""

    def test_get_course_list(self, student_headers):
        """
        ============================================================
        编号：CRS-001
        模块：课程模块
        接口：GET /api/courses/
        前置条件：学生已登录；种子数据中已有 4 门课程
        测试步骤：
          1. 携带学生 Token 发送 GET 请求
          2. 检查响应状态码是否为 200
          3. 检查返回列表长度是否 >= 4（种子数据）
          4. 检查每个课程是否包含必要字段（id, name）
        预期结果：状态码 200，返回至少 4 门课程的列表
        测试数据：使用学生 Token
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/courses/", headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 4, f"课程数不足，实际: {len(data)}"
        for course in data:
            assert "id" in course
            assert "name" in course

    def test_get_course_list_without_token(self):
        """
        ============================================================
        编号：CRS-002
        模块：课程模块
        接口：GET /api/courses/
        前置条件：不携带 Token
        测试步骤：
          1. 不携带 Token 发送 GET 请求
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，未授权
        测试数据：无
        优先级：P1
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/courses/")
        assert response.status_code == 401


# ==============================================================
# 获取课程详情
# ==============================================================

class TestCourseDetail:
    """GET /api/courses/{course_id} — 获取课程详情"""

    def test_get_course_detail(self, student_headers):
        """
        ============================================================
        编号：CRS-003
        模块：课程模块
        接口：GET /api/courses/{course_id}
        前置条件：课程 ID=1 存在于种子数据中
        测试步骤：
          1. 请求课程 ID=1 的详情
          2. 检查响应状态码是否为 200
          3. 检查返回的课程信息是否包含 id、name、description
        预期结果：状态码 200，返回完整的课程信息
        测试数据：course_id=1
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/courses/1", headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == 1
        assert "name" in data

    def test_get_course_not_found(self, student_headers):
        """
        ============================================================
        编号：CRS-004
        模块：课程模块
        接口：GET /api/courses/{course_id}
        前置条件：课程 ID=99999 不存在
        测试步骤：
          1. 请求不存在的课程 ID=99999
          2. 检查响应状态码是否为 404
          3. 检查错误信息是否包含 "课程不存在"
        预期结果：状态码 404，返回 "课程不存在"
        测试数据：course_id=99999
        优先级：P1
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/courses/99999", headers=student_headers)
        assert response.status_code == 404
        assert "课程不存在" in response.json()["detail"]


# ==============================================================
# 创建课程（管理员）
# ==============================================================

class TestCourseCreate:
    """POST /api/courses/ — 创建课程（仅管理员）"""

    def test_admin_create_course(self, admin_headers):
        """
        ============================================================
        编号：CRS-005
        模块：课程模块
        接口：POST /api/courses/
        前置条件：管理员已登录
        测试步骤：
          1. 管理员发送 POST 请求创建新课程
          2. 检查响应状态码是否为 200
          3. 检查返回的课程名是否与请求一致
          4. 保存课程 ID 供后续测试使用
        预期结果：状态码 200，课程创建成功
        测试数据：name="自动化测试课程_<时间戳>", description="由自动化测试创建"
        优先级：P0
        ============================================================
        """
        global created_course_id
        course_name = f"自动化测试课程_{int(time.time())}"
        response = requests.post(f"{BASE_URL}/api/courses/", json={
            "name": course_name,
            "description": "由自动化测试创建"
        }, headers=admin_headers)
        assert response.status_code == 200, f"创建课程失败: {response.text}"
        data = response.json()
        assert data["name"] == course_name
        assert "id" in data
        created_course_id = data["id"]

    def test_student_create_course_forbidden(self, student_headers):
        """
        ============================================================
        编号：CRS-006
        模块：课程模块
        接口：POST /api/courses/
        前置条件：学生已登录（非管理员）
        测试步骤：
          1. 学生发送 POST 请求创建课程
          2. 检查响应状态码是否为 403
          3. 检查错误信息是否包含 "需要管理员权限"
        预期结果：状态码 403，权限不足
        测试数据：使用学生 Token
        优先级：P1
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/courses/", json={
            "name": "学生创建的课程",
            "description": "应该被拒绝"
        }, headers=student_headers)
        assert response.status_code == 403
        assert "需要管理员权限" in response.json()["detail"]


# ==============================================================
# 修改课程（管理员）
# ==============================================================

class TestCourseUpdate:
    """PUT /api/courses/{course_id} — 修改课程（仅管理员）"""

    def test_admin_update_course(self, admin_headers):
        """
        ============================================================
        编号：CRS-007
        模块：课程模块
        接口：PUT /api/courses/{course_id}
        前置条件：管理员已登录；测试中已创建课程（created_course_id）
        测试步骤：
          1. 管理员发送 PUT 请求修改课程名称
          2. 检查响应状态码是否为 200
          3. 检查返回的课程名是否已更新
        预期结果：状态码 200，课程名已更新
        测试数据：name="已修改的测试课程"
        优先级：P1
        ============================================================
        """
        global created_course_id
        if created_course_id is None:
            pytest.skip("前置条件不满足：未创建测试课程")

        response = requests.put(
            f"{BASE_URL}/api/courses/{created_course_id}",
            json={"name": "已修改的测试课程"},
            headers=admin_headers
        )
        assert response.status_code == 200
        assert response.json()["name"] == "已修改的测试课程"

    def test_update_nonexistent_course(self, admin_headers):
        """
        ============================================================
        编号：CRS-008
        模块：课程模块
        接口：PUT /api/courses/{course_id}
        前置条件：课程 ID=99999 不存在
        测试步骤：
          1. 管理员尝试修改不存在的课程
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "课程不存在"
        测试数据：course_id=99999
        优先级：P2
        ============================================================
        """
        response = requests.put(f"{BASE_URL}/api/courses/99999", json={
            "name": "不存在的课程"
        }, headers=admin_headers)
        assert response.status_code == 404


# ==============================================================
# 删除课程（管理员）
# ==============================================================

class TestCourseDelete:
    """DELETE /api/courses/{course_id} — 删除课程（仅管理员）"""

    def test_admin_delete_course(self, admin_headers):
        """
        ============================================================
        编号：CRS-009
        模块：课程模块
        接口：DELETE /api/courses/{course_id}
        前置条件：管理员已登录；测试中已创建课程（created_course_id）
        测试步骤：
          1. 管理员发送 DELETE 请求删除测试课程
          2. 检查响应状态码是否为 200
          3. 检查返回信息是否包含 "删除成功"
          4. 再次 GET 该课程确认已被删除
        预期结果：状态码 200，课程被删除
        测试数据：使用 created_course_id
        优先级：P1
        ============================================================
        """
        global created_course_id
        if created_course_id is None:
            pytest.skip("前置条件不满足：未创建测试课程")

        response = requests.delete(
            f"{BASE_URL}/api/courses/{created_course_id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        assert "删除成功" in response.json()["message"]

        # 验证已删除
        check = requests.get(
            f"{BASE_URL}/api/courses/{created_course_id}",
            headers=admin_headers
        )
        assert check.status_code == 404
        created_course_id = None  # 清理

    def test_delete_nonexistent_course(self, admin_headers):
        """
        ============================================================
        编号：CRS-010
        模块：课程模块
        接口：DELETE /api/courses/{course_id}
        前置条件：课程 ID=99999 不存在
        测试步骤：
          1. 管理员尝试删除不存在的课程
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "课程不存在"
        测试数据：course_id=99999
        优先级：P2
        ============================================================
        """
        response = requests.delete(f"{BASE_URL}/api/courses/99999", headers=admin_headers)
        assert response.status_code == 404
