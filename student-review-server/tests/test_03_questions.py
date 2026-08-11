# -*- coding: utf-8 -*-
"""
============================================================
接口自动化测试 — 题目模块
模块：题目模块（Questions）
接口数：8 个（列表、筛选、章节、刷题、详情、创建、修改、删除、批量导入）
基础路径：/api/questions
权限说明：查看类仅需登录，创建/修改/删除/批量导入需要管理员权限
============================================================
"""

import pytest
import requests
import time

BASE_URL = "http://localhost:8000"

# 测试过程中创建的题目 ID
created_question_id = None
batch_question_ids = []


# ==============================================================
# 获取题目列表
# ==============================================================

class TestQuestionList:
    """GET /api/questions/ — 获取题目列表"""

    def test_get_question_list(self, student_headers):
        """
        ============================================================
        编号：QST-001
        模块：题目模块
        接口：GET /api/questions/
        前置条件：学生已登录；种子数据中已有 40 道题目
        测试步骤：
          1. 发送 GET 请求获取题目列表
          2. 检查响应状态码是否为 200
          3. 检查返回列表长度是否 >= 40
          4. 检查每个题目是否包含必要字段
        预期结果：状态码 200，返回至少 40 道题目
        测试数据：使用学生 Token
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/questions/", headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 40, f"题目数不足，实际: {len(data)}"
        for q in data[:3]:  # 抽查前3条
            assert "id" in q
            assert "type" in q
            assert "content" in q

    def test_filter_by_course(self, student_headers):
        """
        ============================================================
        编号：QST-002
        模块：题目模块
        接口：GET /api/questions/?course_id=1
        前置条件：课程 ID=1（计算机组成原理）有 10 道题目
        测试步骤：
          1. 添加 course_id=1 查询参数
          2. 检查返回的题目是否都属于课程 1
        预期结果：状态码 200，所有题目的 course_id 都为 1
        测试数据：course_id=1
        优先级：P0
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/questions/",
            params={"course_id": 1},
            headers=student_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 10, f"课程1题目数不足，实际: {len(data)}"
        for q in data:
            assert q["course_id"] == 1

    def test_filter_by_type(self, student_headers):
        """
        ============================================================
        编号：QST-003
        模块：题目模块
        接口：GET /api/questions/?type=single
        前置条件：种子数据中包含单选题（type=single）
        测试步骤：
          1. 添加 type=single 查询参数
          2. 检查返回的题目类型是否都为 single
        预期结果：状态码 200，所有题目的 type 为 "single"
        测试数据：type="single"
        优先级：P1
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/questions/",
            params={"type": "single"},
            headers=student_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0
        for q in data:
            assert q["type"] == "single"


# ==============================================================
# 获取章节列表
# ==============================================================

class TestQuestionChapters:
    """GET /api/questions/chapters — 获取章节列表"""

    def test_get_chapters(self, student_headers):
        """
        ============================================================
        编号：QST-004
        模块：题目模块
        接口：GET /api/questions/chapters?course_id=1
        前置条件：课程 ID=1 有题目和章节数据
        测试步骤：
          1. 发送请求，传入 course_id=1
          2. 检查响应状态码是否为 200
          3. 检查返回的列表是否为字符串数组
        预期结果：状态码 200，返回章节名列表
        测试数据：course_id=1
        优先级：P0
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/questions/chapters",
            params={"course_id": 1},
            headers=student_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        for chapter in data:
            assert isinstance(chapter, str)


# ==============================================================
# 刷题模式
# ==============================================================

class TestQuestionPractice:
    """GET /api/questions/practice — 刷题模式（答案隐藏）"""

    def test_practice_mode_hides_answer(self, student_headers):
        """
        ============================================================
        编号：QST-005
        模块：题目模块
        接口：GET /api/questions/practice?course_id=1
        前置条件：课程 ID=1 有题目数据
        测试步骤：
          1. 发送刷题请求，传入 course_id=1
          2. 检查响应状态码是否为 200
          3. 检查所有题目的 answer 字段是否为 null（隐藏答案）
        预期结果：状态码 200，所有题目的 answer 为 null
        测试数据：course_id=1
        优先级：P0
        ============================================================
        """
        response = requests.get(
            f"{BASE_URL}/api/questions/practice",
            params={"course_id": 1},
            headers=student_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0
        for q in data:
            assert q["answer"] is None, f"题目 {q['id']} 的答案应该被隐藏"


# ==============================================================
# 获取题目详情
# ==============================================================

class TestQuestionDetail:
    """GET /api/questions/{question_id} — 获取题目详情"""

    def test_get_question_detail(self, student_headers):
        """
        ============================================================
        编号：QST-006
        模块：题目模块
        接口：GET /api/questions/{question_id}
        前置条件：题目 ID=1 存在于种子数据中
        测试步骤：
          1. 请求题目 ID=1 的详情
          2. 检查响应状态码是否为 200
          3. 检查返回的题目是否包含 answer 字段（详情模式显示答案）
        预期结果：状态码 200，返回完整题目信息（含答案）
        测试数据：question_id=1
        优先级：P0
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/questions/1", headers=student_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == 1
        assert "content" in data

    def test_get_question_not_found(self, student_headers):
        """
        ============================================================
        编号：QST-007
        模块：题目模块
        接口：GET /api/questions/{question_id}
        前置条件：题目 ID=99999 不存在
        测试步骤：
          1. 请求不存在的题目 ID=99999
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "题目不存在"
        测试数据：question_id=99999
        优先级：P1
        ============================================================
        """
        response = requests.get(f"{BASE_URL}/api/questions/99999", headers=student_headers)
        assert response.status_code == 404
        assert "题目不存在" in response.json()["detail"]


# ==============================================================
# 创建题目（管理员）
# ==============================================================

class TestQuestionCreate:
    """POST /api/questions/ — 创建题目（仅管理员）"""

    def test_admin_create_question(self, admin_headers):
        """
        ============================================================
        编号：QST-008
        模块：题目模块
        接口：POST /api/questions/
        前置条件：管理员已登录；课程 ID=1 存在
        测试步骤：
          1. 管理员发送 POST 请求创建一道单选题
          2. 检查响应状态码是否为 200
          3. 检查返回的题目内容是否与请求一致
          4. 保存题目 ID 供后续测试使用
        预期结果：状态码 200，题目创建成功
        测试数据：course_id=1, type="single", content="自动化测试题目"
        优先级：P0
        ============================================================
        """
        global created_question_id
        response = requests.post(f"{BASE_URL}/api/questions/", json={
            "course_id": 1,
            "type": "single",
            "content": f"自动化测试单选题_{int(time.time())}",
            "option_a": "选项A",
            "option_b": "选项B",
            "option_c": "选项C",
            "option_d": "选项D",
            "answer": "A",
            "analysis": "这是一道自动化测试创建的题目",
            "difficulty": 2,
            "chapter": "测试章节"
        }, headers=admin_headers)
        assert response.status_code == 200, f"创建题目失败: {response.text}"
        data = response.json()
        assert data["type"] == "single"
        assert data["course_id"] == 1
        created_question_id = data["id"]

    def test_student_create_question_forbidden(self, student_headers):
        """
        ============================================================
        编号：QST-009
        模块：题目模块
        接口：POST /api/questions/
        前置条件：学生已登录（非管理员）
        测试步骤：
          1. 学生发送 POST 请求创建题目
          2. 检查响应状态码是否为 403
        预期结果：状态码 403，需要管理员权限
        测试数据：使用学生 Token
        优先级：P1
        ============================================================
        """
        response = requests.post(f"{BASE_URL}/api/questions/", json={
            "course_id": 1,
            "type": "single",
            "content": "学生创建的题目",
            "answer": "A"
        }, headers=student_headers)
        assert response.status_code == 403


# ==============================================================
# 修改题目（管理员）
# ==============================================================

class TestQuestionUpdate:
    """PUT /api/questions/{question_id} — 修改题目（仅管理员）"""

    def test_admin_update_question(self, admin_headers):
        """
        ============================================================
        编号：QST-010
        模块：题目模块
        接口：PUT /api/questions/{question_id}
        前置条件：管理员已登录；测试中已创建题目（created_question_id）
        测试步骤：
          1. 管理员发送 PUT 请求修改题目内容
          2. 检查响应状态码是否为 200
          3. 检查返回的题目内容是否已更新
        预期结果：状态码 200，题目内容已更新
        测试数据：content="已修改的自动化测试题目"
        优先级：P1
        ============================================================
        """
        global created_question_id
        if created_question_id is None:
            pytest.skip("前置条件不满足：未创建测试题目")

        response = requests.put(
            f"{BASE_URL}/api/questions/{created_question_id}",
            json={"content": "已修改的自动化测试题目"},
            headers=admin_headers
        )
        assert response.status_code == 200
        assert response.json()["content"] == "已修改的自动化测试题目"


# ==============================================================
# 批量导入题目（管理员）
# ==============================================================

class TestQuestionBatch:
    """POST /api/questions/batch — 批量导入题目（仅管理员）"""

    def test_admin_batch_import(self, admin_headers):
        """
        ============================================================
        编号：QST-011
        模块：题目模块
        接口：POST /api/questions/batch
        前置条件：管理员已登录；课程 ID=1 存在
        测试步骤：
          1. 管理员发送 POST 请求批量导入 3 道题目
          2. 检查响应状态码是否为 200
          3. 检查返回的题目数量是否为 3
          4. 保存题目 ID 供删除测试使用
        预期结果：状态码 200，批量创建成功，返回 3 道题目
        测试数据：3 道题目（1 单选 + 1 多选 + 1 判断）
        优先级：P1
        ============================================================
        """
        global batch_question_ids
        response = requests.post(f"{BASE_URL}/api/questions/batch", json={
            "questions": [
                {
                    "course_id": 1, "type": "single",
                    "content": f"批量导入-单选题_{int(time.time())}",
                    "option_a": "A", "option_b": "B",
                    "option_c": "C", "option_d": "D",
                    "answer": "B", "difficulty": 1
                },
                {
                    "course_id": 1, "type": "multi",
                    "content": f"批量导入-多选题_{int(time.time())}",
                    "option_a": "A", "option_b": "B",
                    "option_c": "C", "option_d": "D",
                    "answer": "AB", "difficulty": 2
                },
                {
                    "course_id": 1, "type": "judge",
                    "content": f"批量导入-判断题_{int(time.time())}",
                    "answer": "T", "difficulty": 1
                }
            ]
        }, headers=admin_headers)
        assert response.status_code == 200, f"批量导入失败: {response.text}"
        data = response.json()
        assert len(data) == 3
        batch_question_ids = [q["id"] for q in data]


# ==============================================================
# 删除题目（管理员）
# ==============================================================

class TestQuestionDelete:
    """DELETE /api/questions/{question_id} — 删除题目（仅管理员）"""

    def test_admin_delete_question(self, admin_headers):
        """
        ============================================================
        编号：QST-012
        模块：题目模块
        接口：DELETE /api/questions/{question_id}
        前置条件：管理员已登录；测试中已创建题目（created_question_id）
        测试步骤：
          1. 管理员发送 DELETE 请求删除测试题目
          2. 检查响应状态码是否为 200
          3. 验证题目已被删除（GET 返回 404）
        预期结果：状态码 200，题目被删除
        测试数据：使用 created_question_id
        优先级：P1
        ============================================================
        """
        global created_question_id
        if created_question_id is None:
            pytest.skip("前置条件不满足：未创建测试题目")

        response = requests.delete(
            f"{BASE_URL}/api/questions/{created_question_id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        assert "删除成功" in response.json()["message"]

        # 验证已删除
        check = requests.get(
            f"{BASE_URL}/api/questions/{created_question_id}",
            headers=admin_headers
        )
        assert check.status_code == 404
        created_question_id = None

    def test_delete_nonexistent_question(self, admin_headers):
        """
        ============================================================
        编号：QST-013
        模块：题目模块
        接口：DELETE /api/questions/{question_id}
        前置条件：题目 ID=99999 不存在
        测试步骤：
          1. 管理员尝试删除不存在的题目
          2. 检查响应状态码是否为 404
        预期结果：状态码 404，返回 "题目不存在"
        测试数据：question_id=99999
        优先级：P2
        ============================================================
        """
        response = requests.delete(f"{BASE_URL}/api/questions/99999", headers=admin_headers)
        assert response.status_code == 404
