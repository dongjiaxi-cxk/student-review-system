<template>
  <div>
    <h3 style="margin-bottom: 16px;">✏️ 在线刷题</h3>

    <!-- Course & Chapter Select -->
    <el-card v-if="!selectedCourse" shadow="hover">
      <p style="margin-bottom: 16px; color: #606266;">请选择课程开始刷题：</p>
      <el-row :gutter="16">
        <el-col :span="6" v-for="c in courses" :key="c.id">
          <el-button style="width: 100%; height: 60px;" @click="selectCourse(c.id, c.name)">{{ c.name }}</el-button>
        </el-col>
      </el-row>
    </el-card>

    <template v-else>
      <div style="margin-bottom: 16px; display: flex; gap: 12px; align-items: center;">
        <el-tag size="large">{{ courseName }}</el-tag>
        <el-select v-model="selectedChapter" placeholder="选择章节" clearable style="width: 200px;" @change="loadQuestions">
          <el-option v-for="ch in chapters" :key="ch" :label="ch" :value="ch" />
        </el-select>
        <el-button type="primary" @click="loadQuestions">刷新</el-button>
        <el-button @click="selectedCourse = null">切换课程</el-button>
      </div>

      <div v-if="questions.length === 0">
        <el-empty description="该课程暂无题目" />
      </div>

      <div v-else>
        <el-card shadow="hover" style="margin-bottom: 20px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
            <el-tag>第 {{ currentIndex + 1 }} / {{ questions.length }} 题</el-tag>
            <div style="display: flex; gap: 8px;">
              <el-tag type="info">{{ typeLabel(currentQuestion.type) }}</el-tag>
              <el-tag type="warning">难度 {{ currentQuestion.difficulty }}</el-tag>
              <el-button :icon="isFavorite ? 'StarFilled' : 'Star'" circle size="small" :type="isFavorite ? 'warning' : 'default'" @click="toggleFavorite" />
            </div>
          </div>

          <h4 style="margin-bottom: 16px; line-height: 1.6;">{{ currentQuestion.content }}</h4>

          <div v-if="currentQuestion.type === 'single'">
            <el-radio-group v-model="userAnswer" style="display: flex; flex-direction: column; gap: 12px;">
              <el-radio v-if="currentQuestion.option_a" value="A" border>{{ currentQuestion.option_a }}</el-radio>
              <el-radio v-if="currentQuestion.option_b" value="B" border>{{ currentQuestion.option_b }}</el-radio>
              <el-radio v-if="currentQuestion.option_c" value="C" border>{{ currentQuestion.option_c }}</el-radio>
              <el-radio v-if="currentQuestion.option_d" value="D" border>{{ currentQuestion.option_d }}</el-radio>
            </el-radio-group>
          </div>
          <div v-else-if="currentQuestion.type === 'multi'">
            <el-checkbox-group v-model="multiAnswer" style="display: flex; flex-direction: column; gap: 12px;">
              <el-checkbox v-if="currentQuestion.option_a" value="A" border>{{ currentQuestion.option_a }}</el-checkbox>
              <el-checkbox v-if="currentQuestion.option_b" value="B" border>{{ currentQuestion.option_b }}</el-checkbox>
              <el-checkbox v-if="currentQuestion.option_c" value="C" border>{{ currentQuestion.option_c }}</el-checkbox>
              <el-checkbox v-if="currentQuestion.option_d" value="D" border>{{ currentQuestion.option_d }}</el-checkbox>
            </el-checkbox-group>
          </div>
          <div v-else>
            <el-radio-group v-model="userAnswer" style="display: flex; flex-direction: column; gap: 12px;">
              <el-radio value="A" border>{{ currentQuestion.option_a }}</el-radio>
              <el-radio value="B" border>{{ currentQuestion.option_b }}</el-radio>
            </el-radio-group>
          </div>

          <div style="margin-top: 20px; display: flex; gap: 12px;">
            <el-button type="primary" @click="submitCurrent" :disabled="submitted">提交答案</el-button>
            <el-button @click="prevQuestion" :disabled="currentIndex === 0">上一题</el-button>
            <el-button @click="nextQuestion" :disabled="currentIndex >= questions.length - 1">下一题</el-button>
          </div>
        </el-card>

        <!-- Result -->
        <el-card v-if="submitted" shadow="hover" :style="{ borderLeft: '4px solid ' + (result.is_correct ? '#67C23A' : '#F56C6C') }">
          <el-result :icon="result.is_correct ? 'success' : 'error'" :title="result.is_correct ? '回答正确！' : '回答错误'" :sub-title="'正确答案：' + result.correct_answer">
          </el-result>
          <div v-if="result.analysis" style="padding: 16px; background: #f5f7fa; border-radius: 8px;">
            <strong>📖 解析：</strong>{{ result.analysis }}
          </div>
        </el-card>
      </div>
    </template>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getCourses } from '../api/course'
import { getPracticeQuestions, getChapters, submitAnswer, addFavorite, removeFavorite, checkFavorite } from '../api/question'

export default {
  name: 'QuestionPractice',
  props: { courseId: [String, Number] },
  setup(props) {
    const route = useRoute()
    const courses = ref([])
    const selectedCourse = ref(null)
    const courseName = ref('')
    const chapters = ref([])
    const selectedChapter = ref('')
    const questions = ref([])
    const currentIndex = ref(0)
    const userAnswer = ref('')
    const multiAnswer = ref([])
    const submitted = ref(false)
    const result = ref({})
    const isFavorite = ref(false)

    const currentQuestion = computed(() => questions.value[currentIndex.value] || {})

    const typeLabel = (t) => ({ single: '单选题', multi: '多选题', judge: '判断题' }[t] || t)

    const selectCourse = async (id, name) => {
      selectedCourse.value = id
      courseName.value = name
      try {
        const ch = await getChapters(id)
        chapters.value = ch
      } catch (e) {}
      await loadQuestions()
    }

    const loadQuestions = async () => {
      try {
        questions.value = await getPracticeQuestions(selectedCourse.value, selectedChapter.value || undefined)
        currentIndex.value = 0
        resetAnswer()
      } catch (e) {}
    }

    const resetAnswer = () => {
      userAnswer.value = ''
      multiAnswer.value = []
      submitted.value = false
      result.value = {}
      isFavorite.value = false
    }

    watch(currentIndex, async () => {
      resetAnswer()
      if (currentQuestion.value.id) {
        try {
          const r = await checkFavorite(currentQuestion.value.id)
          isFavorite.value = r.is_favorite
        } catch (e) {}
      }
    })

    const submitCurrent = async () => {
      const answer = currentQuestion.value.type === 'multi' ? multiAnswer.value.sort().join('') : userAnswer.value
      if (!answer) return
      try {
        result.value = await submitAnswer({ question_id: currentQuestion.value.id, user_answer: answer })
        submitted.value = true
      } catch (e) {}
    }

    const prevQuestion = () => { if (currentIndex.value > 0) currentIndex.value-- }
    const nextQuestion = () => { if (currentIndex.value < questions.value.length - 1) currentIndex.value++ }

    const toggleFavorite = async () => {
      try {
        if (isFavorite.value) {
          await removeFavorite(currentQuestion.value.id)
          isFavorite.value = false
        } else {
          await addFavorite(currentQuestion.value.id)
          isFavorite.value = true
        }
      } catch (e) {}
    }

    onMounted(async () => {
      try {
        courses.value = await getCourses()
        const id = props.courseId || route.params.courseId
        if (id) {
          const c = courses.value.find(c => c.id == id)
          if (c) selectCourse(c.id, c.name)
        }
      } catch (e) {}
    })

    return {
      courses, selectedCourse, courseName, chapters, selectedChapter,
      questions, currentIndex, currentQuestion, userAnswer, multiAnswer,
      submitted, result, isFavorite,
      typeLabel, selectCourse, loadQuestions, submitCurrent, prevQuestion, nextQuestion, toggleFavorite
    }
  }
}
</script>
