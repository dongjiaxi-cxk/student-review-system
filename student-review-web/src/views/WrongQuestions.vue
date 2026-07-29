<template>
  <div>
    <h3 style="margin-bottom: 20px;">❌ 错题本</h3>
    <el-select v-model="selectedCourse" placeholder="筛选课程" clearable style="margin-bottom: 16px; width: 200px;" @change="loadData">
      <el-option v-for="c in courses" :key="c.id" :label="c.name" :value="c.id" />
    </el-select>

    <div v-for="item in wrongList" :key="item.id" style="margin-bottom: 16px;">
      <el-card shadow="hover" :style="{ borderLeft: '4px solid #F56C6C' }">
        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
          <div>
            <el-tag size="small" type="danger">错误 {{ item.wrong_count }} 次</el-tag>
            <el-tag size="small" type="info" style="margin-left: 8px;">{{ typeLabel(item.question.type) }}</el-tag>
          </div>
          <div style="display: flex; gap: 8px;">
            <el-button size="small" type="primary" @click="openRetry(item)">重做</el-button>
            <el-button size="small" type="danger" @click="removeWrong(item.question_id)">移除</el-button>
          </div>
        </div>
        <h4 style="margin: 12px 0; line-height: 1.6;">{{ item.question.content }}</h4>
        <p style="color: #606266;" v-if="item.question.option_a">A. {{ item.question.option_a }}</p>
        <p style="color: #606266;" v-if="item.question.option_b">B. {{ item.question.option_b }}</p>
        <p style="color: #606266;" v-if="item.question.option_c">C. {{ item.question.option_c }}</p>
        <p style="color: #606266;" v-if="item.question.option_d">D. {{ item.question.option_d }}</p>
        <el-collapse style="margin-top: 12px;">
          <el-collapse-item title="查看答案与解析">
            <p>正确答案：<el-tag type="success">{{ item.question.answer }}</el-tag></p>
            <p v-if="item.question.analysis" style="margin-top: 8px; color: #606266;">解析：{{ item.question.analysis }}</p>
          </el-collapse-item>
        </el-collapse>
      </el-card>
    </div>

    <el-empty v-if="wrongList.length === 0" description="暂无错题，继续保持！" />

    <!-- Retry Dialog -->
    <el-dialog v-model="retryVisible" title="重做题目" width="500px">
      <div v-if="retryItem">
        <h4 style="margin-bottom: 16px;">{{ retryItem.question.content }}</h4>
        <el-radio-group v-if="retryItem.question.type !== 'multi'" v-model="retryAnswer" style="display: flex; flex-direction: column; gap: 10px;">
          <el-radio v-if="retryItem.question.option_a" value="A" border>{{ retryItem.question.option_a }}</el-radio>
          <el-radio v-if="retryItem.question.option_b" value="B" border>{{ retryItem.question.option_b }}</el-radio>
          <el-radio v-if="retryItem.question.option_c" value="C" border>{{ retryItem.question.option_c }}</el-radio>
          <el-radio v-if="retryItem.question.option_d" value="D" border>{{ retryItem.question.option_d }}</el-radio>
        </el-radio-group>
        <el-checkbox-group v-else v-model="retryMultiAnswer" style="display: flex; flex-direction: column; gap: 10px;">
          <el-checkbox v-if="retryItem.question.option_a" value="A" border>{{ retryItem.question.option_a }}</el-checkbox>
          <el-checkbox v-if="retryItem.question.option_b" value="B" border>{{ retryItem.question.option_b }}</el-checkbox>
          <el-checkbox v-if="retryItem.question.option_c" value="C" border>{{ retryItem.question.option_c }}</el-checkbox>
          <el-checkbox v-if="retryItem.question.option_d" value="D" border>{{ retryItem.question.option_d }}</el-checkbox>
        </el-checkbox-group>
      </div>
      <template #footer>
        <el-button @click="retryVisible = false">取消</el-button>
        <el-button type="primary" @click="submitRetry">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { getCourses } from '../api/course'
import { getWrongQuestions, retryWrongQuestion, removeWrongQuestion } from '../api/question'
import { ElMessage } from 'element-plus'

export default {
  name: 'WrongQuestions',
  setup() {
    const courses = ref([])
    const selectedCourse = ref(null)
    const wrongList = ref([])
    const retryVisible = ref(false)
    const retryItem = ref(null)
    const retryAnswer = ref('')
    const retryMultiAnswer = ref([])

    const typeLabel = (t) => ({ single: '单选', multi: '多选', judge: '判断' }[t] || t)

    const loadData = async () => {
      try { wrongList.value = await getWrongQuestions(selectedCourse.value || undefined) } catch (e) {}
    }

    const openRetry = (item) => {
      retryItem.value = item
      retryAnswer.value = ''
      retryMultiAnswer.value = []
      retryVisible.value = true
    }

    const submitRetry = async () => {
      const answer = retryItem.value.question.type === 'multi' ? retryMultiAnswer.value.sort().join('') : retryAnswer.value
      try {
        const res = await retryWrongQuestion(retryItem.value.question_id, answer)
        if (res.is_correct) {
          ElMessage.success('回答正确！已从错题本移除')
        } else {
          ElMessage.warning('回答错误，正确答案：' + res.correct_answer)
        }
        retryVisible.value = false
        loadData()
      } catch (e) {}
    }

    const removeWrong = async (qid) => {
      try {
        await removeWrongQuestion(qid)
        ElMessage.success('已移除')
        loadData()
      } catch (e) {}
    }

    onMounted(async () => {
      try { courses.value = await getCourses() } catch (e) {}
      loadData()
    })

    return { courses, selectedCourse, wrongList, retryVisible, retryItem, retryAnswer, retryMultiAnswer, typeLabel, loadData, openRetry, submitRetry, removeWrong }
  }
}
</script>
