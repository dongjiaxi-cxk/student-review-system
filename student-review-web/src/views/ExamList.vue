<template>
  <div>
    <h3 style="margin-bottom: 20px;">📝 模拟考试</h3>
    <el-row :gutter="20">
      <el-col :span="8" v-for="exam in exams" :key="exam.id" style="margin-bottom: 20px;">
        <el-card shadow="hover">
          <h4>{{ exam.name }}</h4>
          <div style="margin: 12px 0; color: #909399; font-size: 13px;">
            <p>⏱ 时长：{{ exam.duration }} 分钟</p>
            <p>📊 总分：{{ exam.total_score }} 分</p>
            <p>📋 题目数：{{ exam.question_count }} 题</p>
          </div>
          <el-button type="primary" style="width: 100%;" @click="startExam(exam)">开始考试</el-button>
        </el-card>
      </el-col>
    </el-row>
    <el-empty v-if="exams.length === 0" description="暂无可用考试" />

    <el-divider>我的考试记录</el-divider>
    <el-table :data="records" stripe>
      <el-table-column prop="exam_id" label="考试ID" width="80" />
      <el-table-column prop="score" label="得分" width="80" />
      <el-table-column prop="start_time" label="开始时间" />
      <el-table-column prop="end_time" label="结束时间" />
    </el-table>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getExams, getExamRecords, startExam as apiStartExam } from '../api/exam'
import { ElMessageBox } from 'element-plus'

export default {
  name: 'ExamList',
  setup() {
    const router = useRouter()
    const exams = ref([])
    const records = ref([])

    onMounted(async () => {
      try { exams.value = await getExams() } catch (e) {}
      try { records.value = await getExamRecords() } catch (e) {}
    })

    const startExam = async (exam) => {
      try {
        await ElMessageBox.confirm(`确定开始考试「${exam.name}」吗？考试时长 ${exam.duration} 分钟，开始后计时开始。`, '开始考试', { type: 'warning' })
        const res = await apiStartExam(exam.id)
        sessionStorage.setItem('examData', JSON.stringify(res))
        router.push(`/exam/${exam.id}/take`)
      } catch (e) {}
    }

    return { exams, records, startExam }
  }
}
</script>
