<template>
  <div>
    <h3 style="margin-bottom: 20px;">🎯 管理后台</h3>
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover" style="text-align: center; border-top: 4px solid #409EFF;">
          <div style="font-size: 36px; font-weight: bold; color: #409EFF;">{{ stats.user_count || 0 }}</div>
          <div style="color: #909399; margin-top: 4px;">学生数量</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" style="text-align: center; border-top: 4px solid #67C23A;">
          <div style="font-size: 36px; font-weight: bold; color: #67C23A;">{{ stats.question_count || 0 }}</div>
          <div style="color: #909399; margin-top: 4px;">题目数量</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" style="text-align: center; border-top: 4px solid #E6A23C;">
          <div style="font-size: 36px; font-weight: bold; color: #E6A23C;">{{ stats.exam_record_count || 0 }}</div>
          <div style="color: #909399; margin-top: 4px;">考试次数</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" style="text-align: center; border-top: 4px solid #F56C6C;">
          <div style="font-size: 36px; font-weight: bold; color: #F56C6C;">{{ stats.overall_accuracy || 0 }}%</div>
          <div style="color: #909399; margin-top: 4px;">总正确率</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="8">
        <el-card shadow="hover" style="text-align: center;">
          <div style="font-size: 28px; font-weight: bold;">{{ stats.course_count || 0 }}</div>
          <div style="color: #909399;">课程数量</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" style="text-align: center;">
          <div style="font-size: 28px; font-weight: bold;">{{ stats.exam_count || 0 }}</div>
          <div style="color: #909399;">考试数量</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" style="text-align: center;">
          <div style="font-size: 28px; font-weight: bold;">{{ stats.answer_count || 0 }}</div>
          <div style="color: #909399;">答题总数</div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { getAdminStatistics } from '../../api/statistics'

export default {
  name: 'AdminDashboard',
  setup() {
    const stats = ref({})
    onMounted(async () => {
      try { stats.value = await getAdminStatistics() } catch (e) {}
    })
    return { stats }
  }
}
</script>
