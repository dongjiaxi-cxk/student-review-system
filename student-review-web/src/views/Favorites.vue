<template>
  <div>
    <h3 style="margin-bottom: 20px;">⭐ 我的收藏</h3>
    <div v-for="q in favorites" :key="q.id" style="margin-bottom: 12px;">
      <el-card shadow="hover">
        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
          <el-tag size="small">{{ typeLabel(q.type) }}</el-tag>
          <el-button size="small" type="danger" @click="removeFav(q.id)">取消收藏</el-button>
        </div>
        <h4 style="margin: 12px 0; line-height: 1.6;">{{ q.content }}</h4>
        <p v-if="q.option_a" style="color: #606266;">A. {{ q.option_a }}</p>
        <p v-if="q.option_b" style="color: #606266;">B. {{ q.option_b }}</p>
        <p v-if="q.option_c" style="color: #606266;">C. {{ q.option_c }}</p>
        <p v-if="q.option_d" style="color: #606266;">D. {{ q.option_d }}</p>
        <el-collapse style="margin-top: 8px;">
          <el-collapse-item title="查看答案">
            <p>正确答案：<el-tag type="success">{{ q.answer }}</el-tag></p>
            <p v-if="q.analysis" style="margin-top: 6px;">解析：{{ q.analysis }}</p>
          </el-collapse-item>
        </el-collapse>
      </el-card>
    </div>
    <el-empty v-if="favorites.length === 0" description="暂无收藏题目" />
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { getFavorites, removeFavorite } from '../api/question'
import { ElMessage } from 'element-plus'

export default {
  name: 'Favorites',
  setup() {
    const favorites = ref([])
    const typeLabel = (t) => ({ single: '单选', multi: '多选', judge: '判断' }[t] || t)

    const loadData = async () => {
      try { favorites.value = await getFavorites() } catch (e) {}
    }

    const removeFav = async (qid) => {
      try {
        await removeFavorite(qid)
        ElMessage.success('已取消收藏')
        loadData()
      } catch (e) {}
    }

    onMounted(loadData)
    return { favorites, typeLabel, removeFav }
  }
}
</script>
