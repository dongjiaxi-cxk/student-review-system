# -*- coding: utf-8 -*-
"""
============================================================
接口自动化测试 — 答题模块
模块：答题模块（Answers）
接口数：2 个（提交答案、答题记录）
基础路径：/api/answers
权限说明：仅需登录，无需管理员权限
特殊说明：多选题答案按字母排序后比较（如 "CBA" == "ABC"）
============================================================
"""

import pytest
import requests

BASE_URL = "http://localhost:8000"


# ==============================================================
# 提交答案
# ==============================================================

class TestAnswerSubmit:
    """POST /api/answers/submit — 提交答案"""

    def test_submit_correct_answer(self, student_headers):
        """
        ============================================================
        编号：ANS-001
        模块：答题模块
        接口：POST /api/answers/submit
        前置条件：学生已登录；题目 ID=1 存在于种子数据中
        测试步骤：
          1. 先 GET 题目详情获取正确答案
          2. 提交正确答案
          3. 检查响应状态码是否为 200
          4. 检查 is_correct 是否为 true
          5. 检查 correct_answer 是否与题目答案一致
        预期结果：状态码 200，is_correct=true
        测试数据：question_id=1, user_answer=题目正确答案
        优先级：P0
        ============================================================
        """
        # 先获取题目的正确答案
        question_resp = requests.get(f"{BASE_URL}/api/questions/1", headers=student_headers)
        assert question_resp.status_code == 200
        correct_answer = question_resp.json()["answer"]

        # 提交正确答案
        response = requests.post(f"{BASE_URL}/api/answers/submit", json={
            "question_id": 1,
            "user_answer": correct_answer
        }, headers=student_headers)
        assert response.status_code == 200, f"提交答案失败: {response.text}"
        data = response.json()
        assert data["is_correct"] is True
        assert data["correct_answer"] == correct_answer

    def test_submit_wrong_answer(self, student_headers):
        """
        ============================================================
        编号：ANS-002
        模块：答题模块
        接口：POST /api/answers/submit
        前置条件：学生已登录；题目 ID=2 存在于种子数据中
        测试步骤：
          1. 先 GET 题目详情获取正确答案
          2. 提交一个错误答案（与正确答案不同）
          3. 检查响应状态码是否为 200
          4. 检查 is_correct 是否为 false
          5. 检查 correct_answer 是否返回正确答案
        预期结果：状态码 200，is_correct=false，显示正确答案
        测试数据：question_id=2, user_answer="WRONG_ANSWER"
        优先级：P0
        ============================================================
        """
        # 获取题目信息
        question_resp = requests.get(f"{BASE_URL}/api/questions/2", headers=student_headers)
        assert question_resp.status_code == 200
        correct_answer = question_resp.json()["answer"]

        # 构造一个错误答案（确保与正确答案不同）
        wrong_answer = "ZZZZZ" if correct_answer != "ZZZZZ" else "XXXXX"

        response = requests.post(f"{BASE_URL}/api/answers/submit", json={
            "question_id": 2,
            "user_answer": wrong_answer
        }, headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["is_correct"] is False
        assert data["correct_answer"] == correct_answer

    def test_submit_multi_choice_unordered(self, student_headers):
        """
        ============================================================
        编号：ANS-003
        模块：答题模块
        接口：POST /api/answers/submit
        前置条件：种子数据中存在多选题（type=multi）
        测试步骤：
          1. 找到一道多选题
          2. 获取正确答案
          3. 将答案字母打乱顺序提交（如正确答案 "AB" → 提交 "BA"）
          4. 检查 is_correct 是否为 true
        预期结果：状态码 200，乱序的多选答案仍判为正确
        测试数据：多选题，答案乱序提交
        优先级：P1
        ============================================================
        """
        # 找到一道多选题
        questions_resp = requests.get(
            f"{BASE_URL}/api/questions/",
            params={"type": "multi"},
            headers=student_headers
        )
        assert questions_resp.status_code == 200
        multi_questions = questions_resp.json()
        if len(multi_questions) == 0:
            pytest.skip("没有找到多选题")

        question = multi_questions[0]
        correct_answer = question["answer"]

        # 打乱答案顺序（反转）
        reversed_answer = correct_answer[::-1]

        response = requests.post(f"{BASE_URL}/api/answers/submit", json={
            "question_id": question["id"],
            "user_answer": reversed_answer
        }, headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["is_correct"] is True, \
            f"多选题乱序答案应判为正确: 提交={reversed_answer}, 正确={correct_answer}"

    def test_submit_answer_question_not_found(self, student_headers):
        """
        ============================================================
        编号：ANS-004
        模块：答题模块
        接口：POST /api/answers/submit
        前置条件：题目 ID=99999 不存在
        测试步骤：
          1. 提交不存在的题目答案
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "题目不存在"
        测试数据：question_id=99999
        优先级：P1
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/answers/submit", json={
            "question_id": 99999,
            "user_answer": "A"
        }, headers=student_headers)
        assert response.status_code == 404

    def test_submit_answer_without_token(self):
        """
        ============================================================
        编号：ANS-005
        模块：答题模块
        接口：POST /api/answers/submit
        前置条件：不携带 Token
        测试步骤：
          1. 不携带 Token 提交答案
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，未授权
        测试数据：无
        优先级：P1
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/answers/submit", json={
            "question_id": 1,
            "user_answer": "A"
        })
        assert response.status_code == 401


# ==============================================================
# 获取答题记录
# ==============================================================

class TestAnswerRecords:
    """GET /api/answers/records — 获取答题记录"""

    def test_get_answer_records(self, student_headers):
        """
        ============================================================
        编号：ANS-006
        模块：答题模块
        接口：GET /api/answers/records
        前置条件：学生已登录；前面已提交过答案
        测试步骤：
          1. 发送 GET 请求获取答题记录
          2. 检查响应状态码是否为 200
          3. 检查返回列表是否为数组
          4. 检查每条记录是否包含必要字段
        预期结果：状态码 200，返回答题记录列表
        测试数据：使用学生 Token
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/answers/records", headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            record = data[0]
            assert "id" in record
            assert "question_id" in record
            assert "is_correct" in record

    def test_get_answer_records_by_course(self, student_headers):
        """
        ============================================================
        编号：ANS-007
        模块：答题模块
        接口：GET /api/answers/records?course_id=1
        前置条件：学生已登录；课程 ID=1 有答题记录
        测试步骤：
          1. 添加 course_id=1 查询参数
          2. 检查响应状态码是否为 200
          3. 检查返回的记录列表
        预期结果：状态码 200，返回课程 1 的答题记录
        测试数据：course_id=1
        优先级：P1
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/answers/records",
            params={"course_id": 1},
            headers=student_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
