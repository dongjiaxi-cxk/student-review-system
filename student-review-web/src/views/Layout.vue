<template>
  <el-container style="height: 100vh">
    <!-- Sidebar -->
    <el-aside :width="isCollapse ? '64px' : '220px'" style="transition: width 0.3s; background: #304156;">
      <div class="logo">
        <el-icon :size="24" color="#fff"><Reading /></el-icon>
        <span v-show="!isCollapse" class="logo-text">复习做题系统</span>
      </div>
      <el-menu
        :default-active="$route.path"
        router
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
        :collapse="isCollapse"
      >
        <template v-if="userRole === 'admin'">
          <el-menu-item index="/admin">
            <el-icon><DataAnalysis /></el-icon>
            <template #title>管理首页</template>
          </el-menu-item>
          <el-menu-item index="/admin/users">
            <el-icon><User /></el-icon>
            <template #title>用户管理</template>
          </el-menu-item>
          <el-menu-item index="/admin/courses">
            <el-icon><Collection /></el-icon>
            <template #title>课程管理</template>
          </el-menu-item>
          <el-menu-item index="/admin/questions">
            <el-icon><EditPen /></el-icon>
            <template #title>题库管理</template>
          </el-menu-item>
          <el-menu-item index="/admin/exams">
            <el-icon><Document /></el-icon>
            <template #title>试卷管理</template>
          </el-menu-item>
          <el-menu-item index="/admin/statistics">
            <el-icon><TrendCharts /></el-icon>
            <template #title>数据统计</template>
          </el-menu-item>
        </template>
        <template v-else>
          <el-menu-item index="/home">
            <el-icon><HomeFilled /></el-icon>
            <template #title>首页</template>
          </el-menu-item>
          <el-menu-item index="/courses">
            <el-icon><Collection /></el-icon>
            <template #title>课程中心</template>
          </el-menu-item>
          <el-menu-item index="/practice">
            <el-icon><EditPen /></el-icon>
            <template #title>在线刷题</template>
          </el-menu-item>
          <el-menu-item index="/exams">
            <el-icon><Document /></el-icon>
            <template #title>模拟考试</template>
          </el-menu-item>
          <el-menu-item index="/wrong-questions">
            <el-icon><WarningFilled /></el-icon>
            <template #title>错题本</template>
          </el-menu-item>
          <el-menu-item index="/favorites">
            <el-icon><Star /></el-icon>
            <template #title>我的收藏</template>
          </el-menu-item>
          <el-menu-item index="/learning-record">
            <el-icon><TrendCharts /></el-icon>
            <template #title>学习记录</template>
          </el-menu-item>
        </template>
      </el-menu>
    </el-aside>

    <el-container>
      <!-- Header -->
      <el-header style="display: flex; align-items: center; justify-content: space-between; background: #fff; box-shadow: 0 1px 4px rgba(0,0,0,0.08); padding: 0 20px;">
        <el-icon :size="20" style="cursor:pointer" @click="isCollapse = !isCollapse"><Fold v-if="!isCollapse" /><Expand v-else /></el-icon>
        <div style="display: flex; align-items: center; gap: 16px;">
          <el-tag :type="userRole === 'admin' ? 'danger' : 'success'" size="small">{{ userRole === 'admin' ? '管理员' : '学生' }}</el-tag>
          <span style="color: #606266; font-size: 14px;">{{ username }}</span>
          <el-dropdown @command="handleCommand">
            <el-icon :size="18" style="cursor:pointer"><ArrowDown /></el-icon>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人信息</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- Main content -->
      <el-main style="background: #f5f7fa; overflow-y: auto;">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'

export default {
  name: 'Layout',
  setup() {
    const router = useRouter()
    const isCollapse = ref(false)
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    const username = computed(() => user.username || '')
    const userRole = computed(() => user.role || 'student')

    const handleCommand = (cmd) => {
      if (cmd === 'logout') {
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        router.push('/login')
      } else if (cmd === 'profile') {
        router.push('/profile')
      }
    }

    return { isCollapse, username, userRole, handleCommand }
  }
}
</script>

<style scoped>
.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}
.logo-text {
  color: #fff;
  font-size: 16px;
  font-weight: bold;
  white-space: nowrap;
}
.el-menu {
  border-right: none;
}
</style>
