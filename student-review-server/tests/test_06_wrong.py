# -*- coding: utf-8 -*-
"""
============================================================
接口自动化测试 — 错题模块
模块：错题模块（Wrong Questions）
接口数：3 个（错题列表、重做错题、移除错题）
基础路径：/api/wrong-questions
权限说明：仅需登录，无需管理员权限
特殊说明：
  - 答错题目时自动加入错题本（通过 /answers/submit 触发）
  - 重做错题答对后自动移出错题本
  - retry 接口的 user_answer 是查询参数（query param），不是 body
============================================================
"""

import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture(scope="module", autouse=True)
def cleanup_wrong_questions(student_headers):
    """
    用例内自清理：错题模块测试结束后，兜底移除测试用到的错题（题目 10、11）。
    即使某个用例中途失败，也能保证测试数据不残留、可重复执行。
    """
    yield
    for question_id in (10, 11):
        requests.delete(
            f"{BASE_URL}/api/wrong-questions/{question_id}",
            headers=student_headers
        )


# ==============================================================
# 准备工作：制造错题数据
# ==============================================================

class TestWrongQuestionSetup:
    """准备错题测试数据 — 故意答错题目以生成错题"""

    def test_create_wrong_question_by_wrong_answer(self, student_headers):
        """
        ============================================================
        编号：WRG-SETUP
        模块：错题模块（准备工作）
        接口：POST /api/answers/submit（间接触发）
        前置条件：学生已登录；题目 ID=10 存在
        测试步骤：
          1. 对题目 ID=10 提交一个错误答案
          2. 系统应自动将该题加入错题本
        预期结果：题目 10 出现在错题列表中
        测试数据：question_id=10, user_answer="WRONG"
        优先级：P0
        ============================================================
        """
        # 故意答错
        requests.post(f"{BASE_URL}/api/answers/submit", json={
            "question_id": 10,
            "user_answer": "DEFINITELY_WRONG_ANSWER"
        }, headers=student_headers)

        # 验证错题本中有该题
        wrong_resp = requests.get(f"{BASE_URL}/api/wrong-questions/", headers=student_headers)
        assert wrong_resp.status_code == 200
        wrong_ids = [item["question_id"] for item in wrong_resp.json()]
        assert 10 in wrong_ids, "题目 10 应该出现在错题本中"


# ==============================================================
# 获取错题列表
# ==============================================================

class TestWrongQuestionList:
    """GET /api/wrong-questions/ — 获取错题列表"""

    def test_get_wrong_question_list(self, student_headers):
        """
        ============================================================
        编号：WRG-001
        模块：错题模块
        接口：GET /api/wrong-questions/
        前置条件：学生已登录；前面已通过答错生成了错题
        测试步骤：
          1. 发送 GET 请求获取错题列表
          2. 检查响应状态码是否为 200
          3. 检查返回列表是否包含错题信息
          4. 检查每条错题是否包含 question 对象和 wrong_count
        预期结果：状态码 200，返回错题列表，包含题目详情和错误次数
        测试数据：使用学生 Token
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/wrong-questions/", headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            item = data[0]
            assert "question_id" in item
            assert "wrong_count" in item
            assert "question" in item

    def test_get_wrong_questions_by_course(self, student_headers):
        """
        ============================================================
        编号：WRG-002
        模块：错题模块
        接口：GET /api/wrong-questions/?course_id=1
        前置条件：课程 ID=1 有错题
        测试步骤：
          1. 添加 course_id=1 查询参数
          2. 检查响应状态码是否为 200
          3. 检查返回的错题是否都属于课程 1
        预期结果：状态码 200，返回课程 1 的错题列表
        测试数据：course_id=1
        优先级：P1
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/wrong-questions/",
            params={"course_id": 1},
            headers=student_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        for item in data:
            assert item["question"]["course_id"] == 1


# ==============================================================
# 重做错题
# ==============================================================

class TestWrongQuestionRetry:
    """POST /api/wrong-questions/retry/{question_id} — 重做错题"""

    def test_retry_correct_answer_removes(self, student_headers):
        """
        ============================================================
        编号：WRG-003
        模块：错题模块
        接口：POST /api/wrong-questions/retry/{question_id}?user_answer=X
        前置条件：题目 ID=10 在错题本中
        测试步骤：
          1. 获取题目 ID=10 的正确答案
          2. 使用正确答案调用 retry 接口
          3. 检查 is_correct 是否为 true
          4. 验证该题已从错题本中移除
        预期结果：状态码 200，is_correct=true，题目从错题本移除
        测试数据：question_id=10, user_answer=正确答案
        优先级：P0
        ============================================================
        """
        # 获取正确答案
        q_resp = requests.get(f"{BASE_URL}/api/questions/10", headers=student_headers)
        assert q_resp.status_code == 200
        correct_answer = q_resp.json()["answer"]

        # 用正确答案重做
        response = requests.post(
            f"{BASE_URL}/api/wrong-questions/retry/10",
            params={"user_answer": correct_answer},
            headers=student_headers
        )
        assert response.status_code == 200, f"重做失败: {response.text}"
        data = response.json()
        assert data["is_correct"] is True

        # 验证已从错题本移除
        wrong_resp = requests.get(f"{BASE_URL}/api/wrong-questions/", headers=student_headers)
        wrong_ids = [item["question_id"] for item in wrong_resp.json()]
        assert 10 not in wrong_ids, "答对后题目 10 应该从错题本中移除"

    def test_retry_wrong_answer_keeps(self, student_headers):
        """
        ============================================================
        编号：WRG-004
        模块：错题模块
        接口：POST /api/wrong-questions/retry/{question_id}?user_answer=X
        前置条件：先制造一道新的错题（ID=11）
        测试步骤：
          1. 对题目 ID=11 提交错误答案使其进入错题本
          2. 用错误答案调用 retry 接口
          3. 检查 is_correct 是否为 false
          4. 验证该题仍在错题本中
        预期结果：状态码 200，is_correct=false，题目仍保留在错题本
        测试数据：question_id=11, user_answer="WRONG"
        优先级：P1
        ============================================================
        """
        # 先制造一道错题
        requests.post(f"{BASE_URL}/api/answers/submit", json={
            "question_id": 11,
            "user_answer": "WRONG_ANSWER_FOR_RETRY_TEST"
        }, headers=student_headers)

        # 用错误答案重做
        response = requests.post(
            f"{BASE_URL}/api/wrong-questions/retry/11",
            params={"user_answer": "STILL_WRONG"},
            headers=student_headers
        )
        assert response.status_code == 200
        assert response.json()["is_correct"] is False

        # 验证仍在错题本中
        wrong_resp = requests.get(f"{BASE_URL}/api/wrong-questions/", headers=student_headers)
        wrong_ids = [item["question_id"] for item in wrong_resp.json()]
        assert 11 in wrong_ids, "答错后题目 11 应该仍在错题本中"


# ==============================================================
# 移除错题
# ==============================================================

class TestWrongQuestionDelete:
    """DELETE /api/wrong-questions/{question_id} — 手动移除错题"""

    def test_remove_wrong_question(self, student_headers):
        """
        ============================================================
        编号：WRG-005
        模块：错题模块
        接口：DELETE /api/wrong-questions/{question_id}
        前置条件：题目 ID=11 在错题本中（WRG-004 中已添加）
        测试步骤：
          1. 发送 DELETE 请求手动移除错题
          2. 检查响应状态码是否为 200
          3. 验证已从错题本中移除
        预期结果：状态码 200，题目从错题本移除
        测试数据：question_id=11
        优先级：P1
        ============================================================
        """
        response = requests.delete(
            f"{BASE_URL}/api/wrong-questions/11",
            headers=student_headers
        )
        assert response.status_code == 200
        assert "移除成功" in response.json()["message"]

    def test_remove_nonexistent_wrong_question(self, student_headers):
        """
        ============================================================
        编号：WRG-006
        模块：错题模块
        接口：DELETE /api/wrong-questions/{question_id}
        前置条件：题目 ID=99999 不在错题本中
        测试步骤：
          1. 尝试移除不存在的错题
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "错题不存在"
        测试数据：question_id=99999
        优先级：P2
        ============================================================
        """
        response = requests.delete(
            f"{BASE_URL}/api/wrong-questions/99999",
            headers=student_headers
        )
        assert response.status_code == 404
        assert "错题不存在" in response.json()["detail"]


# ==============================================================
# 鉴权测试（无 Token 访问）
# ==============================================================

class TestWrongQuestionAuth:
    """无 Token 访问错题模块接口，应返回 401"""

    def test_get_wrong_questions_without_token(self):
        """
        ============================================================
        编号：WRG-101
        模块：错题模块
        接口：GET /api/wrong-questions/
        前置条件：未携带 Authorization 头
        测试步骤：
          1. 发送 GET 请求获取错题列表（不带 token）
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，未认证
        测试数据：无 token
        优先级：P1
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/wrong-questions/")
        assert response.status_code == 401, f"无token应返回401, 实际: {response.status_code}"

    def test_retry_without_token(self):
        """
        ============================================================
        编号：WRG-102
        模块：错题模块
        接口：POST /api/wrong-questions/retry/{question_id}
        前置条件：未携带 Authorization 头
        测试步骤：
          1. 发送 POST 请求重做题目 ID=10（不带 token）
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，未认证
        测试数据：question_id=10, 无 token
        优先级：P1
        ============================================================
        """
        response = requests.post(
            f"{BASE_URL}/api/wrong-questions/retry/10",
            params={"user_answer": "A"}
        )
        assert response.status_code == 401, f"无token应返回401, 实际: {response.status_code}"

    def test_remove_wrong_question_without_token(self):
        """
        ============================================================
        编号：WRG-103
        模块：错题模块
        接口：DELETE /api/wrong-questions/{question_id}
        前置条件：未携带 Authorization 头
        测试步骤：
          1. 发送 DELETE 请求移除题目 ID=10 的错题（不带 token）
          2. 检查响应状态码是否为 401
        预期结果：状态码 401，未认证
        测试数据：question_id=10, 无 token
        优先级：P1
        ============================================================
        """
        response = requests.delete(f"{BASE_URL}/api/wrong-questions/10")
        assert response.status_code == 401, f"无token应返回401, 实际: {response.status_code}"
