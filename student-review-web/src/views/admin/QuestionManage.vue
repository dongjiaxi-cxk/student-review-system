<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
      <h3>📝 题库管理</h3>
      <div style="display: flex; gap: 8px;">
        <el-select v-model="filter.course_id" placeholder="筛选课程" clearable style="width: 160px;" @change="loadData">
          <el-option v-for="c in courses" :key="c.id" :label="c.name" :value="c.id" />
        </el-select>
        <el-select v-model="filter.type" placeholder="题型" clearable style="width: 100px;" @change="loadData">
          <el-option label="单选" value="single" />
          <el-option label="多选" value="multi" />
          <el-option label="判断" value="judge" />
        </el-select>
        <el-button type="primary" @click="openDialog()">新增题目</el-button>
      </div>
    </div>

    <el-table :data="questions" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="content" label="题目内容" show-overflow-tooltip />
      <el-table-column prop="type" label="题型" width="80">
        <template #default="{ row }">
          <el-tag size="small">{{ typeLabel(row.type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="difficulty" label="难度" width="80">
        <template #default="{ row }">
          <el-rate v-model="row.difficulty" disabled :max="5" />
        </template>
      </el-table-column>
      <el-table-column prop="chapter" label="章节" width="120" />
      <el-table-column prop="answer" label="答案" width="80" />
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button size="small" @click="openDialog(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- Question Dialog -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑题目' : '新增题目'" width="700px" top="5vh">
      <el-form :model="form" label-width="80px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="所属课程">
              <el-select v-model="form.course_id" style="width: 100%;">
                <el-option v-for="c in courses" :key="c.id" :label="c.name" :value="c.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="题型">
              <el-select v-model="form.type" style="width: 100%;">
                <el-option label="单选题" value="single" />
                <el-option label="多选题" value="multi" />
                <el-option label="判断题" value="judge" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="题目内容">
          <el-input v-model="form.content" type="textarea" :rows="3" />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="章节">
              <el-input v-model="form.chapter" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="难度">
              <el-rate v-model="form.difficulty" :max="5" />
            </el-form-item>
          </el-col>
        </el-row>
        <template v-if="form.type !== 'judge'">
          <el-form-item label="选项A"><el-input v-model="form.option_a" /></el-form-item>
          <el-form-item label="选项B"><el-input v-model="form.option_b" /></el-form-item>
          <el-form-item label="选项C"><el-input v-model="form.option_c" /></el-form-item>
          <el-form-item label="选项D"><el-input v-model="form.option_d" /></el-form-item>
        </template>
        <el-form-item label="正确答案">
          <el-input v-model="form.answer" placeholder="如 A, AB, A(判断正确)" />
        </el-form-item>
        <el-form-item label="解析">
          <el-input v-model="form.analysis" type="textarea" :rows="2" />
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
import { getQuestions, createQuestion, updateQuestion, deleteQuestion } from '../../api/question'
import { getCourses } from '../../api/course'
import { ElMessage, ElMessageBox } from 'element-plus'

export default {
  name: 'QuestionManage',
  setup() {
    const questions = ref([])
    const courses = ref([])
    const dialogVisible = ref(false)
    const isEdit = ref(false)
    const editId = ref(null)
    const filter = reactive({ course_id: null, type: '' })
    const defaultForm = { course_id: null, type: 'single', content: '', option_a: '', option_b: '', option_c: '', option_d: '', answer: '', analysis: '', difficulty: 1, chapter: '' }
    const form = reactive({ ...defaultForm })

    const typeLabel = (t) => ({ single: '单选', multi: '多选', judge: '判断' }[t] || t)

    const loadData = async () => {
      const params = {}
      if (filter.course_id) params.course_id = filter.course_id
      if (filter.type) params.type = filter.type
      try { questions.value = await getQuestions(params) } catch (e) {}
    }

    const openDialog = (row) => {
      if (row) {
        isEdit.value = true
        editId.value = row.id
        Object.assign(form, row)
      } else {
        isEdit.value = false
        editId.value = null
        Object.assign(form, { ...defaultForm })
      }
      dialogVisible.value = true
    }

    const handleSave = async () => {
      try {
        if (isEdit.value) {
          await updateQuestion(editId.value, form)
        } else {
          await createQuestion(form)
        }
        ElMessage.success('保存成功')
        dialogVisible.value = false
        loadData()
      } catch (e) {}
    }

    const handleDelete = async (id) => {
      try {
        await ElMessageBox.confirm('确定删除该题目吗？', '确认', { type: 'warning' })
        await deleteQuestion(id)
        ElMessage.success('删除成功')
        loadData()
      } catch (e) {}
    }

    onMounted(async () => {
      try { courses.value = await getCourses() } catch (e) {}
      loadData()
    })

    return { questions, courses, dialogVisible, isEdit, form, filter, typeLabel, loadData, openDialog, handleSave, handleDelete }
  }
}
</script>
