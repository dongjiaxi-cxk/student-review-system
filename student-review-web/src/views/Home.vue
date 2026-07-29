<template>
  <div class="home-page">
    <div class="welcome">
      <h2>👋 欢迎回来，{{ user.username }}！</h2>
      <p>今天也要加油学习哦～</p>
    </div>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card" style="border-left: 4px solid #409EFF;">
          <div class="stat-value">{{ stats.course_count || 0 }}</div>
          <div class="stat-label">课程数量</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card" style="border-left: 4px solid #67C23A;">
          <div class="stat-value">{{ stats.total_answered || 0 }}</div>
          <div class="stat-label">已刷题目</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card" style="border-left: 4px solid #E6A23C;">
          <div class="stat-value">{{ stats.accuracy || 0 }}%</div>
          <div class="stat-label">正确率</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card" style="border-left: 4px solid #F56C6C;">
          <div class="stat-value">{{ stats.exam_count || 0 }}</div>
          <div class="stat-label">考试次数</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header><span style="font-weight:bold">📊 学习趋势</span></template>
          <div ref="chartRef" style="height: 320px;"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header><span style="font-weight:bold">📝 最近答题</span></template>
          <div v-if="stats.recent_records && stats.recent_records.length">
            <div v-for="(r, i) in stats.recent_records" :key="i" class="recent-item">
              <el-icon :color="r.is_correct ? '#67C23A' : '#F56C6C'" :size="16">
                <CircleCheckFilled v-if="r.is_correct" />
                <CircleCloseFilled v-else />
              </el-icon>
              <span style="margin-left: 8px; color: #606266;">题目 #{{ r.question_id }}</span>
              <el-tag :type="r.is_correct ? 'success' : 'danger'" size="small" style="margin-left: auto;">
                {{ r.is_correct ? '正确' : '错误' }}
              </el-tag>
            </div>
          </div>
          <el-empty v-else description="暂无答题记录" :image-size="80" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { ref, onMounted, nextTick } from 'vue'
import { getStudentDashboard, getLearningTrend } from '../api/statistics'
import * as echarts from 'echarts'

export default {
  name: 'Home',
  setup() {
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    const stats = ref({})
    const chartRef = ref(null)

    const loadData = async () => {
      try {
        stats.value = await getStudentDashboard()
      } catch (e) {}
      try {
        const trend = await getLearningTrend(7)
        await nextTick()
        if (chartRef.value) {
          const chart = echarts.init(chartRef.value)
          chart.setOption({
            tooltip: { trigger: 'axis' },
            legend: { data: ['答题数', '正确数', '正确率'] },
            xAxis: { type: 'category', data: trend.map(t => t.date.slice(5)) },
            yAxis: [
              { type: 'value', name: '数量' },
              { type: 'value', name: '正确率(%)', max: 100 }
            ],
            series: [
              { name: '答题数', type: 'bar', data: trend.map(t => t.total), itemStyle: { color: '#409EFF' } },
              { name: '正确数', type: 'bar', data: trend.map(t => t.correct), itemStyle: { color: '#67C23A' } },
              { name: '正确率', type: 'line', yAxisIndex: 1, data: trend.map(t => t.accuracy), itemStyle: { color: '#E6A23C' }, smooth: true }
            ]
          })
          window.addEventListener('resize', () => chart.resize())
        }
      } catch (e) {}
    }

    onMounted(loadData)
    return { user, stats, chartRef }
  }
}
</script>

<style scoped>
.welcome { background: linear-gradient(135deg, #409EFF, #667eea); color: #fff; padding: 24px 30px; border-radius: 8px; }
.welcome h2 { margin-bottom: 4px; }
.stat-card { text-align: center; }
.stat-value { font-size: 32px; font-weight: bold; color: #303133; }
.stat-label { font-size: 14px; color: #909399; margin-top: 4px; }
.recent-item { display: flex; align-items: center; padding: 8px 0; border-bottom: 1px solid #f0f0f0; }
.recent-item:last-child { border-bottom: none; }
</style>
