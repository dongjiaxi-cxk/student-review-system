# -*- coding: utf-8 -*-
"""
============================================================
接口自动化测试 — 统计模块
模块：统计模块（Statistics）
接口数：3 个（仪表盘、学习趋势、管理员统计）
基础路径：/api/statistics
权限说明：仪表盘和学习趋势仅需登录，管理员统计需要管理员权限
============================================================
"""

import pytest
import requests

BASE_URL = "http://localhost:8000"


# ==============================================================
# 学生仪表盘
# ==============================================================

class TestDashboard:
    """GET /api/statistics/dashboard — 学生仪表盘统计"""

    def test_get_dashboard(self, student_headers):
        """
        ============================================================
        编号：STA-001
        模块：统计模块
        接口：GET /api/statistics/dashboard
        前置条件：学生已登录；前面已做过答题操作
        测试步骤：
          1. 发送 GET 请求获取仪表盘数据
          2. 检查响应状态码是否为 200
          3. 检查返回值是否包含必要字段
             - total_answered（总答题数）
             - correct_count（正确数）
             - accuracy（正确率）
             - course_count（课程数）
             - exam_count（考试数）
        预期结果：状态码 200，返回完整的仪表盘统计数据
        测试数据：使用学生 Token
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/statistics/dashboard", headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert "total_answered" in data
        assert "correct_count" in data
        assert "accuracy" in data
        assert "course_count" in data
        assert "exam_count" in data
        # 由于前面已做过答题，total_answered 应 > 0
        assert data["total_answered"] > 0, "仪表盘应显示答题记录"

    def test_get_dashboard_without_token(self):
        """
        ============================================================
        编号：STA-002
        模块：统计模块
        接口：GET /api/statistics/dashboard
        前置条件：不携带 Token
        测试步骤：
          1. 不携带 Token 发送 GET 请求
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，未授权
        测试数据：无
        优先级：P1
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/statistics/dashboard")
        assert response.status_code == 401


# ==============================================================
# 学习趋势
# ==============================================================

class TestLearningTrend:
    """GET /api/statistics/learning-trend — 学习趋势"""

    def test_get_learning_trend_default(self, student_headers):
        """
        ============================================================
        编号：STA-003
        模块：统计模块
        接口：GET /api/statistics/learning-trend
        前置条件：学生已登录
        测试步骤：
          1. 发送 GET 请求获取学习趋势（默认 7 天）
          2. 检查响应状态码是否为 200
          3. 检查返回的数组长度是否 <= 7
          4. 检查每条记录是否包含 date、total、correct、accuracy
        预期结果：状态码 200，返回最多 7 天的学习趋势数据
        测试数据：使用学生 Token（默认 days=7）
        优先级：P0
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/statistics/learning-trend",
            headers=student_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) <= 7
        if len(data) > 0:
            day = data[0]
            assert "date" in day
            assert "total" in day
            assert "correct" in day
            assert "accuracy" in day

    def test_get_learning_trend_custom_days(self, student_headers):
        """
        ============================================================
        编号：STA-004
        模块：统计模块
        接口：GET /api/statistics/learning-trend?days=30
        前置条件：学生已登录
        测试步骤：
          1. 发送 GET 请求，指定 days=30
          2. 检查响应状态码是否为 200
          3. 检查返回的数组长度是否 <= 30
        预期结果：状态码 200，返回最多 30 天的学习趋势数据
        测试数据：days=30
        优先级：P1
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/statistics/learning-trend",
            params={"days": 30},
            headers=student_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) <= 30


# ==============================================================
# 管理员统计
# ==============================================================

class TestAdminStatistics:
    """GET /api/statistics/admin — 管理员统计数据"""

    def test_get_admin_statistics(self, admin_headers):
        """
        ============================================================
        编号：STA-005
        模块：统计模块
        接口：GET /api/statistics/admin
        前置条件：管理员已登录；系统中有用户、题目、课程等数据
        测试步骤：
          1. 发送 GET 请求获取管理员统计数据
          2. 检查响应状态码是否为 200
          3. 检查返回值是否包含：
             - user_count（用户数）
             - question_count（题目数）
             - course_count（课程数）
             - exam_count（考试数）
             - answer_count（答题数）
             - overall_accuracy（整体正确率）
             - popular_questions（热门题目 TOP5）
        预期结果：状态码 200，返回完整的管理员统计数据
        测试数据：使用管理员 Token
        优先级：P0
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/statistics/admin",
            headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "user_count" in data
        assert "question_count" in data
        assert "course_count" in data
        assert "exam_count" in data
        assert "answer_count" in data
        assert "overall_accuracy" in data
        assert "popular_questions" in data

        # 验证数据合理性
        assert data["user_count"] >= 2, "至少有 2 个用户（admin + student）"
        assert data["question_count"] >= 40, "至少有 40 道题目（种子数据）"
        assert data["course_count"] >= 4, "至少有 4 门课程（种子数据）"

    def test_get_admin_statistics_as_student(self, student_headers):
        """
        ============================================================
        编号：STA-006
        模块：统计模块
        接口：GET /api/statistics/admin
        前置条件：学生已登录（非管理员）
        测试步骤：
          1. 学生尝试访问管理员统计接口
          2. 检查响应状态码是否为 403
        预期结果：状态码 403，需要管理员权限
        测试数据：使用学生 Token
        优先级：P1
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/statistics/admin",
            headers=student_headers
        )
        assert response.status_code == 403
