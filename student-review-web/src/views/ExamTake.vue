<template>
  <div v-if="examData">
    <el-card shadow="hover" style="margin-bottom: 16px;">
      <div style="display: flex; justify-content: space-between; align-items: center;">
        <h3>{{ examData.name }}</h3>
        <div style="display: flex; align-items: center; gap: 16px;">
          <el-tag type="danger" size="large">
            ⏱ 剩余时间：{{ formatTime(remaining) }}
          </el-tag>
          <el-button type="danger" @click="handleSubmit(false)" :loading="submitting">提交试卷</el-button>
        </div>
      </div>
    </el-card>

    <el-row :gutter="20">
      <el-col :span="18">
        <el-card shadow="hover">
          <div style="margin-bottom: 12px;">
            <el-tag>第 {{ currentIndex + 1 }} / {{ examData.questions.length }} 题</el-tag>
            <el-tag type="info" style="margin-left: 8px;">{{ typeLabel(currentQuestion.type) }}</el-tag>
          </div>
          <h4 style="margin-bottom: 16px; line-height: 1.6;">{{ currentQuestion.content }}</h4>

          <div v-if="currentQuestion.type === 'single'">
            <el-radio-group v-model="answers[currentQuestion.id]" style="display: flex; flex-direction: column; gap: 12px;">
              <el-radio v-if="currentQuestion.option_a" value="A" border>{{ currentQuestion.option_a }}</el-radio>
              <el-radio v-if="currentQuestion.option_b" value="B" border>{{ currentQuestion.option_b }}</el-radio>
              <el-radio v-if="currentQuestion.option_c" value="C" border>{{ currentQuestion.option_c }}</el-radio>
              <el-radio v-if="currentQuestion.option_d" value="D" border>{{ currentQuestion.option_d }}</el-radio>
            </el-radio-group>
          </div>
          <div v-else-if="currentQuestion.type === 'multi'">
            <el-checkbox-group v-model="multiAnswers[currentQuestion.id]" style="display: flex; flex-direction: column; gap: 12px;">
              <el-checkbox v-if="currentQuestion.option_a" value="A" border>{{ currentQuestion.option_a }}</el-checkbox>
              <el-checkbox v-if="currentQuestion.option_b" value="B" border>{{ currentQuestion.option_b }}</el-checkbox>
              <el-checkbox v-if="currentQuestion.option_c" value="C" border>{{ currentQuestion.option_c }}</el-checkbox>
              <el-checkbox v-if="currentQuestion.option_d" value="D" border>{{ currentQuestion.option_d }}</el-checkbox>
            </el-checkbox-group>
          </div>
          <div v-else>
            <el-radio-group v-model="answers[currentQuestion.id]" style="display: flex; flex-direction: column; gap: 12px;">
              <el-radio value="A" border>{{ currentQuestion.option_a }}</el-radio>
              <el-radio value="B" border>{{ currentQuestion.option_b }}</el-radio>
            </el-radio-group>
          </div>

          <div style="margin-top: 20px;">
            <el-button @click="currentIndex--" :disabled="currentIndex === 0">上一题</el-button>
            <el-button @click="currentIndex++" :disabled="currentIndex >= examData.questions.length - 1">下一题</el-button>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>答题卡</template>
          <div style="display: flex; flex-wrap: wrap; gap: 8px;">
            <el-button
              v-for="(q, i) in examData.questions" :key="q.id"
              :type="answers[q.id] || (multiAnswers[q.id] && multiAnswers[q.id].length) ? 'primary' : 'default'"
              size="small"
              @click="currentIndex = i"
            >{{ i + 1 }}</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
  <el-empty v-else description="考试数据不存在，请重新开始" />
</template>

<script>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { submitExam } from '../api/exam'
import { ElMessage, ElMessageBox } from 'element-plus'

export default {
  name: 'ExamTake',
  props: { examId: [String, Number] },
  setup(props) {
    const router = useRouter()
    const route = useRoute()
    const examData = ref(null)
    const currentIndex = ref(0)
    const remaining = ref(0)
    const submitting = ref(false)
    const answers = reactive({})
    const multiAnswers = reactive({})
    let timer = null

    const currentQuestion = computed(() => examData.value?.questions[currentIndex.value] || {})
    const typeLabel = (t) => ({ single: '单选题', multi: '多选题', judge: '判断题' }[t] || t)
    const formatTime = (s) => `${Math.floor(s / 60)}分${s % 60}秒`

    onMounted(() => {
      const data = JSON.parse(sessionStorage.getItem('examData') || 'null')
      if (!data) return
      examData.value = data
      remaining.value = data.duration * 60
      data.questions.forEach(q => { multiAnswers[q.id] = [] })
      timer = setInterval(() => {
        remaining.value--
        if (remaining.value <= 0) {
          clearInterval(timer)
          handleSubmit(true)
        }
      }, 1000)
    })

    onUnmounted(() => { if (timer) clearInterval(timer) })

    const handleSubmit = async (auto = false) => {
      if (!auto) {
        try { await ElMessageBox.confirm('确定提交试卷吗？', '提交确认') } catch { return }
      } else {
        ElMessage.warning('考试时间到，自动提交！')
      }
      submitting.value = true
      if (timer) clearInterval(timer)
      const answerList = examData.value.questions.map(q => ({
        question_id: q.id,
        user_answer: q.type === 'multi' ? (multiAnswers[q.id] || []).sort().join('') : (answers[q.id] || '')
      }))
      try {
        const res = await submitExam(route.params.examId, { answers: answerList })
        sessionStorage.setItem('examResult', JSON.stringify(res))
        sessionStorage.removeItem('examData')
        router.push(`/exam/${route.params.examId}/result`)
      } catch (e) {} finally { submitting.value = false }
    }

    return { examData, currentIndex, currentQuestion, remaining, submitting, answers, multiAnswers, typeLabel, formatTime, handleSubmit }
  }
}
</script>
