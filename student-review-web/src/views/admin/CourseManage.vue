<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
      <h3>📚 课程管理</h3>
      <el-button type="primary" @click="openDialog()">新增课程</el-button>
    </div>
    <el-table :data="courses" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="课程名称" />
      <el-table-column prop="description" label="简介" />
      <el-table-column prop="create_time" label="创建时间" />
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button size="small" @click="openDialog(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑课程' : '新增课程'" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="课程名称">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="课程简介">
          <el-input v-model="form.description" type="textarea" :rows="3" />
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
import { getCourses, createCourse, updateCourse, deleteCourse } from '../../api/course'
import { ElMessage, ElMessageBox } from 'element-plus'

export default {
  name: 'CourseManage',
  setup() {
    const courses = ref([])
    const dialogVisible = ref(false)
    const isEdit = ref(false)
    const editId = ref(null)
    const form = reactive({ name: '', description: '' })

    const loadData = async () => {
      try { courses.value = await getCourses() } catch (e) {}
    }

    const openDialog = (row) => {
      if (row) {
        isEdit.value = true
        editId.value = row.id
        form.name = row.name
        form.description = row.description || ''
      } else {
        isEdit.value = false
        editId.value = null
        form.name = ''
        form.description = ''
      }
      dialogVisible.value = true
    }

    const handleSave = async () => {
      try {
        if (isEdit.value) {
          await updateCourse(editId.value, form)
        } else {
          await createCourse(form)
        }
        ElMessage.success('保存成功')
        dialogVisible.value = false
        loadData()
      } catch (e) {}
    }

    const handleDelete = async (id) => {
      try {
        await ElMessageBox.confirm('确定删除该课程吗？', '确认', { type: 'warning' })
        await deleteCourse(id)
        ElMessage.success('删除成功')
        loadData()
      } catch (e) {}
    }

    onMounted(loadData)
    return { courses, dialogVisible, isEdit, form, openDialog, handleSave, handleDelete }
  }
}
</script>
