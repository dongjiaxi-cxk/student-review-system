<template>
  <div>
    <h3 style="margin-bottom: 20px;">👤 个人信息</h3>
    <el-card shadow="hover" style="max-width: 500px;">
      <el-form :model="form" label-width="80px">
        <el-form-item label="用户名">
          <el-input :value="user.username" disabled />
        </el-form-item>
        <el-form-item label="角色">
          <el-tag>{{ user.role === 'admin' ? '管理员' : '学生' }}</el-tag>
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="form.password" type="password" placeholder="留空表示不修改" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSave" :loading="loading">保存修改</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { updateProfile } from '../api/auth'
import { ElMessage } from 'element-plus'

export default {
  name: 'Profile',
  setup() {
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    const loading = ref(false)
    const form = reactive({ email: user.email || '', password: '' })

    const handleSave = async () => {
      loading.value = true
      try {
        const data = { email: form.email }
        if (form.password) data.password = form.password
        const res = await updateProfile(data)
        localStorage.setItem('user', JSON.stringify(res))
        ElMessage.success('保存成功')
        form.password = ''
      } catch (e) {} finally { loading.value = false }
    }

    return { user, form, loading, handleSave }
  }
}
</script>
