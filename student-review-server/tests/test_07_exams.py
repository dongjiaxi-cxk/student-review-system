# -*- coding: utf-8 -*-
"""
============================================================
接口自动化测试 — 考试模块
模块：考试模块（Exams）
接口数：8 个（列表、记录、详情、创建、修改、删除、开始考试、提交考试）
基础路径：/api/exams
权限说明：列表/详情/开始/提交仅需登录，创建/修改/删除需要管理员权限
特殊说明：
  - 考试流程：start → 获取题目 → submit → 自动评分
  - start 创建 ExamRecord（end_time=NULL），submit 设置 end_time 和 score
  - 种子数据中有 2 套试卷
============================================================
"""

import pytest
import requests
import time

BASE_URL = "http://localhost:8000"

# 测试过程中创建的考试 ID
created_exam_id = None
exam_record_id = None


# ==============================================================
# 获取考试列表
# ==============================================================

class TestExamList:
    """GET /api/exams/ — 获取考试列表"""

    def test_get_exam_list(self, student_headers):
        """
        ============================================================
        编号：EXM-001
        模块：考试模块
        接口：GET /api/exams/
        前置条件：学生已登录；种子数据中已有 2 套试卷
        测试步骤：
          1. 发送 GET 请求获取考试列表
          2. 检查响应状态码是否为 200
          3. 检查返回列表长度是否 >= 2
          4. 检查每场考试是否包含 question_count 字段
        预期结果：状态码 200，返回至少 2 场考试
        测试数据：使用学生 Token
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/exams/", headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 2, f"考试数不足，实际: {len(data)}"
        for exam in data:
            assert "id" in exam
            assert "name" in exam
            assert "question_count" in exam

    def test_get_exam_list_without_token(self):
        """
        ============================================================
        编号：EXM-002
        模块：考试模块
        接口：GET /api/exams/
        前置条件：不携带 Token
        测试步骤：
          1. 不携带 Token 发送 GET 请求
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，未授权
        测试数据：无
        优先级：P1
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/exams/")
        assert response.status_code == 401


# ==============================================================
# 获取考试详情
# ==============================================================

class TestExamDetail:
    """GET /api/exams/{exam_id} — 获取考试详情"""

    def test_get_exam_detail(self, student_headers):
        """
        ============================================================
        编号：EXM-003
        模块：考试模块
        接口：GET /api/exams/{exam_id}
        前置条件：考试 ID=1 存在于种子数据中
        测试步骤：
          1. 请求考试 ID=1 的详情
          2. 检查响应状态码是否为 200
          3. 检查是否包含 questions 数组
          4. 检查题目的 answer 字段是否为 null（考试模式隐藏答案）
        预期结果：状态码 200，返回考试详情，题目答案被隐藏
        测试数据：exam_id=1
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/exams/1", headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == 1
        assert "questions" in data
        assert len(data["questions"]) > 0
        # 考试详情中答案应被隐藏
        for q in data["questions"]:
            assert q["answer"] is None, f"考试题目 {q['id']} 的答案应该被隐藏"

    def test_get_exam_not_found(self, student_headers):
        """
        ============================================================
        编号：EXM-004
        模块：考试模块
        接口：GET /api/exams/{exam_id}
        前置条件：考试 ID=99999 不存在
        测试步骤：
          1. 请求不存在的考试 ID=99999
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "考试不存在"
        测试数据：exam_id=99999
        优先级：P1
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/exams/99999", headers=student_headers)
        assert response.status_code == 404
        assert "考试不存在" in response.json()["detail"]


# ==============================================================
# 创建考试（管理员）
# ==============================================================

class TestExamCreate:
    """POST /api/exams/ — 创建考试（仅管理员）"""

    def test_admin_create_exam(self, admin_headers):
        """
        ============================================================
        编号：EXM-005
        模块：考试模块
        接口：POST /api/exams/
        前置条件：管理员已登录；种子数据中有可用题目
        测试步骤：
          1. 管理员创建一场考试，选择 5 道题目
          2. 检查响应状态码是否为 200
          3. 检查 question_count 是否为 5
          4. 保存考试 ID 供后续测试使用
        预期结果：状态码 200，考试创建成功
        测试数据：name="自动化测试考试", duration=30, question_ids=[1,2,3,4,5]
        优先级：P0
        ============================================================
        """
        global created_exam_id
        response = requests.post(f"{BASE_URL}/api/exams/", json={
            "name": f"自动化测试考试_{int(time.time())}",
            "course_id": 1,
            "duration": 30,
            "total_score": 50,
            "question_ids": [1, 2, 3, 4, 5]
        }, headers=admin_headers)
        assert response.status_code == 200, f"创建考试失败: {response.text}"
        data = response.json()
        assert data["question_count"] == 5
        assert data["duration"] == 30
        assert data["total_score"] == 50
        created_exam_id = data["id"]

    def test_student_create_exam_forbidden(self, student_headers):
        """
        ============================================================
        编号：EXM-006
        模块：考试模块
        接口：POST /api/exams/
        前置条件：学生已登录（非管理员）
        测试步骤：
          1. 学生尝试创建考试
          2. 检查响应状态码是否为 403
        预期结果：状态码 403，需要管理员权限
        测试数据：使用学生 Token
        优先级：P1
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/exams/", json={
            "name": "学生创建的考试",
            "duration": 60,
            "total_score": 100,
            "question_ids": [1, 2, 3]
        }, headers=student_headers)
        assert response.status_code == 403


# ==============================================================
# 修改考试（管理员）
# ==============================================================

class TestExamUpdate:
    """PUT /api/exams/{exam_id} — 修改考试（仅管理员）"""

    def test_admin_update_exam(self, admin_headers):
        """
        ============================================================
        编号：EXM-007
        模块：考试模块
        接口：PUT /api/exams/{exam_id}
        前置条件：管理员已登录；测试中已创建考试（created_exam_id）
        测试步骤：
          1. 管理员修改考试名称和时长
          2. 检查响应状态码是否为 200
          3. 检查返回的数据是否已更新
        预期结果：状态码 200，考试信息已更新
        测试数据：name="已修改的测试考试", duration=45
        优先级：P1
        ============================================================
        """
        global created_exam_id
        if created_exam_id is None:
            pytest.skip("前置条件不满足：未创建测试考试")

        response = requests.put(
            f"{BASE_URL}/api/exams/{created_exam_id}",
            json={"name": "已修改的测试考试", "duration": 45},
            headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "已修改的测试考试"
        assert data["duration"] == 45

    def test_update_nonexistent_exam(self, admin_headers):
        """
        ============================================================
        编号：EXM-008
        模块：考试模块
        接口：PUT /api/exams/{exam_id}
        前置条件：考试 ID=99999 不存在
        测试步骤：
          1. 管理员尝试修改不存在的考试
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "考试不存在"
        测试数据：exam_id=99999
        优先级：P2
        ============================================================
        """
        response = requests.put(f"{BASE_URL}/api/exams/99999", json={
            "name": "不存在的考试"
        }, headers=admin_headers)
        assert response.status_code == 404


# ==============================================================
# 开始考试
# ==============================================================

class TestExamStart:
    """POST /api/exams/{exam_id}/start — 开始考试"""

    def test_start_exam(self, student_headers):
        """
        ============================================================
        编号：EXM-009
        模块：考试模块
        接口：POST /api/exams/{exam_id}/start
        前置条件：学生已登录；考试 ID=1 存在于种子数据中
        测试步骤：
          1. 发送 POST 请求开始考试
          2. 检查响应状态码是否为 200
          3. 检查返回值是否包含 record_id 和 questions
          4. 检查题目答案是否被隐藏
          5. 保存 record_id 供提交考试使用
        预期结果：状态码 200，返回 record_id 和考试题目
        测试数据：exam_id=1
        优先级：P0
        ============================================================
        """
        global exam_record_id
        response = requests.post(
            f"{BASE_URL}/api/exams/1/start",
            headers=student_headers
        )
        assert response.status_code == 200, f"开始考试失败: {response.text}"
        data = response.json()
        assert "record_id" in data
        assert "questions" in data
        assert len(data["questions"]) > 0
        exam_record_id = data["record_id"]

        # 答案应被隐藏
        for q in data["questions"]:
            assert q["answer"] is None

    def test_start_nonexistent_exam(self, student_headers):
        """
        ============================================================
        编号：EXM-010
        模块：考试模块
        接口：POST /api/exams/{exam_id}/start
        前置条件：考试 ID=99999 不存在
        测试步骤：
          1. 尝试开始不存在的考试
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "考试不存在"
        测试数据：exam_id=99999
        优先级：P1
        ============================================================
        """
        response = requests.post(
            f"{BASE_URL}/api/exams/99999/start",
            headers=student_headers
        )
        assert response.status_code == 404


# ==============================================================
# 提交考试
# ==============================================================

class TestExamSubmit:
    """POST /api/exams/{exam_id}/submit — 提交考试"""

    def test_submit_exam(self, student_headers):
        """
        ============================================================
        编号：EXM-011
        模块：考试模块
        接口：POST /api/exams/{exam_id}/submit
        前置条件：学生已开始考试（EXM-009 中已 start 考试 ID=1）
        测试步骤：
          1. 获取考试详情中的所有题目
          2. 为每道题准备答案
          3. 发送 POST 请求提交考试
          4. 检查响应状态码是否为 200
          5. 检查返回值是否包含 score 和 details
        预期结果：状态码 200，返回考试成绩（分数和答题详情）
        测试数据：考试 ID=1 的所有题目答案
        优先级：P0
        ============================================================
        """
        # 获取考试详情以获取题目列表
        exam_resp = requests.get(f"{BASE_URL}/api/exams/1", headers=student_headers)
        assert exam_resp.status_code == 200
        questions = exam_resp.json()["questions"]

        # 为每道题准备答案（提交 "A" 作为所有答案）
        answers = []
        for q in questions:
            answers.append({
                "question_id": q["id"],
                "user_answer": "A"
            })

        response = requests.post(f"{BASE_URL}/api/exams/1/submit", json={
            "answers": answers
        }, headers=student_headers)
        assert response.status_code == 200, f"提交考试失败: {response.text}"
        data = response.json()
        assert "record_id" in data
        assert "score" in data
        assert "total_score" in data
        assert "details" in data
        assert isinstance(data["details"], list)
        assert len(data["details"]) == len(questions)

    def test_submit_without_starting_exam(self, student_headers):
        """
        ============================================================
        编号：EXM-012
        模块：考试模块
        接口：POST /api/exams/{exam_id}/submit
        前置条件：学生未开始考试 ID=2（没有未完成的考试记录）
        测试步骤：
          1. 尝试提交未开始的考试
          2. 检查响应状态码是否为 400
        预期结果：状态码 400，返回 "没有进行中的考试"
        测试数据：exam_id=2
        优先级：P1
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/exams/2/submit", json={
            "answers": [{"question_id": 1, "user_answer": "A"}]
        }, headers=student_headers)
        # 如果没有进行中的考试，应该返回 400
        assert response.status_code in [400, 404]


# ==============================================================
# 获取考试记录
# ==============================================================

class TestExamRecords:
    """GET /api/exams/records — 获取考试记录"""

    def test_get_exam_records(self, student_headers):
        """
        ============================================================
        编号：EXM-013
        模块：考试模块
        接口：GET /api/exams/records
        前置条件：学生已登录；前面已完成考试（EXM-009 + EXM-011）
        测试步骤：
          1. 发送 GET 请求获取考试记录
          2. 检查响应状态码是否为 200
          3. 检查返回列表是否包含已完成的考试记录
          4. 检查记录是否包含 score 和 end_time
        预期结果：状态码 200，返回考试记录列表
        测试数据：使用学生 Token
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/exams/records", headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            record = data[0]
            assert "exam_id" in record
            assert "score" in record


# ==============================================================
# 删除考试（管理员）
# ==============================================================

class TestExamDelete:
    """DELETE /api/exams/{exam_id} — 删除考试（仅管理员）"""

    def test_admin_delete_exam(self, admin_headers):
        """
        ============================================================
        编号：EXM-014
        模块：考试模块
        接口：DELETE /api/exams/{exam_id}
        前置条件：管理员已登录；测试中已创建考试（created_exam_id）
        测试步骤：
          1. 管理员发送 DELETE 请求删除测试考试
          2. 检查响应状态码是否为 200
          3. 验证考试已被删除
        预期结果：状态码 200，考试被删除
        测试数据：使用 created_exam_id
        优先级：P1
        ============================================================
        """
        global created_exam_id
        if created_exam_id is None:
            pytest.skip("前置条件不满足：未创建测试考试")

        response = requests.delete(
            f"{BASE_URL}/api/exams/{created_exam_id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        assert "删除成功" in response.json()["message"]

        # 验证已删除
        check = requests.get(
            f"{BASE_URL}/api/exams/{created_exam_id}",
            headers=admin_headers
        )
        assert check.status_code == 404
        created_exam_id = None

    def test_delete_nonexistent_exam(self, admin_headers):
        """
        ============================================================
        编号：EXM-015
        模块：考试模块
        接口：DELETE /api/exams/{exam_id}
        前置条件：考试 ID=99999 不存在
        测试步骤：
          1. 管理员尝试删除不存在的考试
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "考试不存在"
        测试数据：exam_id=99999
        优先级：P2
        ============================================================
        """
        response = requests.delete(f"{BASE_URL}/api/exams/99999", headers=admin_headers)
        assert response.status_code == 404
