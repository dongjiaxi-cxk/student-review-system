<template>
  <div>
    <el-card shadow="hover" style="text-align: center; margin-bottom: 20px;">
      <el-result :icon="score >= totalScore * 0.6 ? 'success' : 'error'" :title="`得分：${score} / ${totalScore}`">
        <template #sub-title>
          <p>正确 {{ correctCount }} 题 / 共 {{ details.length }} 题</p>
        </template>
        <template #extra>
          <el-button type="primary" @click="$router.push('/exams')">返回考试列表</el-button>
        </template>
      </el-result>
    </el-card>

    <h4 style="margin-bottom: 12px;">答题详情</h4>
    <el-card v-for="(d, i) in details" :key="i" shadow="hover" style="margin-bottom: 12px;" :style="{ borderLeft: '4px solid ' + (d.is_correct ? '#67C23A' : '#F56C6C') }">
      <div style="display: flex; justify-content: space-between;">
        <span>题目 #{{ d.question_id }}</span>
        <el-tag :type="d.is_correct ? 'success' : 'danger'" size="small">{{ d.is_correct ? '正确' : '错误' }}</el-tag>
      </div>
      <p style="margin-top: 8px; color: #606266;">你的答案：<strong>{{ d.user_answer || '未作答' }}</strong></p>
      <p style="color: #67C23A;">正确答案：<strong>{{ d.correct_answer }}</strong></p>
    </el-card>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'

export default {
  name: 'ExamResult',
  setup() {
    const result = ref({})
    const score = computed(() => result.value.score || 0)
    const totalScore = computed(() => result.value.total_score || 0)
    const details = computed(() => result.value.details || [])
    const correctCount = computed(() => details.value.filter(d => d.is_correct).length)

    onMounted(() => {
      const data = JSON.parse(sessionStorage.getItem('examResult') || '{}')
      result.value = data
    })

    return { result, score, totalScore, details, correctCount }
  }
}
</script>
