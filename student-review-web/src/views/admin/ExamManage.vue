<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
      <h3>📋 试卷管理</h3>
      <el-button type="primary" @click="openDialog()">新增考试</el-button>
    </div>

    <el-table :data="exams" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="考试名称" />
      <el-table-column prop="duration" label="时长(分钟)" width="100" />
      <el-table-column prop="total_score" label="总分" width="80" />
      <el-table-column prop="question_count" label="题目数" width="80" />
      <el-table-column prop="create_time" label="创建时间" />
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button size="small" @click="openEditDialog(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑考试' : '新增考试'" width="700px" top="5vh">
      <el-form :model="form" label-width="100px">
        <el-form-item label="考试名称">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="所属课程">
              <el-select v-model="form.course_id" style="width: 100%;" clearable>
                <el-option v-for="c in courses" :key="c.id" :label="c.name" :value="c.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="时长(分钟)">
              <el-input-number v-model="form.duration" :min="10" :max="180" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="总分">
              <el-input-number v-model="form.total_score" :min="10" :max="200" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="选择题目">
          <el-select v-model="form.course_id" placeholder="先选课程筛选题目" style="width: 100%; margin-bottom: 8px;" @change="loadQuestionsForExam">
            <el-option v-for="c in courses" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
          <div style="max-height: 200px; overflow-y: auto; border: 1px solid #dcdfe6; border-radius: 4px; padding: 8px;">
            <el-checkbox-group v-model="form.question_ids">
              <div v-for="q in availableQuestions" :key="q.id" style="padding: 4px 0;">
                <el-checkbox :value="q.id">{{ typeLabel(q.type) }} - {{ q.content.slice(0, 50) }}{{ q.content.length > 50 ? '...' : '' }}</el-checkbox>
              </div>
              <el-empty v-if="availableQuestions.length === 0" description="请先选择课程" :image-size="40" />
            </el-checkbox-group>
          </div>
          <p style="color: #909399; font-size: 12px; margin-top: 4px;">已选 {{ form.question_ids.length }} 题</p>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { getExams, createExam, updateExam, deleteExam } from '../../api/exam'
import { getCourses } from '../../api/course'
import { getQuestions } from '../../api/question'
import { ElMessage, ElMessageBox } from 'element-plus'

export default {
  name: 'ExamManage',
  setup() {
    const exams = ref([])
    const courses = ref([])
    const dialogVisible = ref(false)
    const isEdit = ref(false)
    const editId = ref(null)
    const availableQuestions = ref([])
    const form = reactive({ name: '', course_id: null, duration: 60, total_score: 100, question_ids: [] })

    const typeLabel = (t) => ({ single: '单选', multi: '多选', judge: '判断' }[t] || t)

    const loadData = async () => {
      try { exams.value = await getExams() } catch (e) {}
    }

    const loadQuestionsForExam = async () => {
      if (!form.course_id) { availableQuestions.value = []; return }
      try { availableQuestions.value = await getQuestions({ course_id: form.course_id }) } catch (e) {}
    }

    const openDialog = () => {
      isEdit.value = false
      editId.value = null
      Object.assign(form, { name: '', course_id: null, duration: 60, total_score: 100, question_ids: [] })
      availableQuestions.value = []
      dialogVisible.value = true
    }

    const openEditDialog = async (row) => {
      isEdit.value = true
      editId.value = row.id
      Object.assign(form, { name: row.name, course_id: row.course_id, duration: row.duration, total_score: row.total_score, question_ids: [] })
      if (row.course_id) await loadQuestionsForExam()
      dialogVisible.value = true
    }

    const handleSave = async () => {
      try {
        if (isEdit.value) {
          await updateExam(editId.value, form)
        } else {
          await createExam(form)
        }
        ElMessage.success('保存成功')
        dialogVisible.value = false
        loadData()
      } catch (e) {}
    }

    const handleDelete = async (id) => {
      try {
        await ElMessageBox.confirm('确定删除该考试吗？', '确认', { type: 'warning' })
        await deleteExam(id)
        ElMessage.success('删除成功')
        loadData()
      } catch (e) {}
    }

    onMounted(async () => {
      try { courses.value = await getCourses() } catch (e) {}
      loadData()
    })

    return { exams, courses, dialogVisible, isEdit, form, availableQuestions, typeLabel, loadData, loadQuestionsForExam, openDialog, openEditDialog, handleSave, handleDelete }
  }
}
</script>
