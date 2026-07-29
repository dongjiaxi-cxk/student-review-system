<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
      <h3>👥 用户管理</h3>
      <el-input v-model="keyword" placeholder="搜索用户名" clearable style="width: 200px;" @input="loadData" />
    </div>
    <el-table :data="users" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="role" label="角色" width="80">
        <template #default="{ row }">
          <el-tag :type="row.role === 'admin' ? 'danger' : 'success'" size="small">{{ row.role === 'admin' ? '管理员' : '学生' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="email" label="邮箱" />
      <el-table-column prop="status" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">{{ row.status === 1 ? '正常' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="create_time" label="注册时间" />
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button size="small" @click="toggleStatus(row.id)">{{ row.status === 1 ? '禁用' : '启用' }}</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { getUsers, toggleUserStatus, deleteUser } from '../../api/user'
import { ElMessage, ElMessageBox } from 'element-plus'

export default {
  name: 'UserManage',
  setup() {
    const users = ref([])
    const keyword = ref('')

    const loadData = async () => {
      try { users.value = await getUsers({ keyword: keyword.value || undefined }) } catch (e) {}
    }

    const toggleStatus = async (id) => {
      try { await toggleUserStatus(id); ElMessage.success('操作成功'); loadData() } catch (e) {}
    }

    const handleDelete = async (id) => {
      try {
        await ElMessageBox.confirm('确定删除该用户吗？', '确认删除', { type: 'warning' })
        await deleteUser(id)
        ElMessage.success('删除成功')
        loadData()
      } catch (e) {}
    }

    onMounted(loadData)
    return { users, keyword, loadData, toggleStatus, handleDelete }
  }
}
</script>
