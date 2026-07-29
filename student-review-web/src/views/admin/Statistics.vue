<template>
  <div>
    <h3 style="margin-bottom: 20px;">📊 数据统计</h3>
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span style="font-weight:bold;">系统概览</span></template>
          <div ref="overviewChart" style="height: 300px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span style="font-weight:bold;">热门题目 (Top 5)</span></template>
          <div ref="popularChart" style="height: 300px;"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { ref, onMounted, nextTick } from 'vue'
import { getAdminStatistics } from '../../api/statistics'
import * as echarts from 'echarts'

export default {
  name: 'Statistics',
  setup() {
    const overviewChart = ref(null)
    const popularChart = ref(null)

    onMounted(async () => {
      try {
        const stats = await getAdminStatistics()
        await nextTick()

        if (overviewChart.value) {
          const chart = echarts.init(overviewChart.value)
          chart.setOption({
            tooltip: { trigger: 'item' },
            series: [{
              type: 'pie',
              radius: ['40%', '70%'],
              data: [
                { value: stats.user_count, name: '学生数' },
                { value: stats.question_count, name: '题目数' },
                { value: stats.course_count, name: '课程数' },
                { value: stats.exam_count, name: '考试数' },
                { value: stats.answer_count, name: '答题数' }
              ],
              emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0,0,0,0.5)' } }
            }]
          })
        }

        if (popularChart.value && stats.popular_questions.length > 0) {
          const chart = echarts.init(popularChart.value)
          chart.setOption({
            tooltip: {},
            xAxis: { type: 'category', data: stats.popular_questions.map(p => '题目#' + p.question_id) },
            yAxis: { type: 'value', name: '答题次数' },
            series: [{
              type: 'bar',
              data: stats.popular_questions.map(p => p.answer_count),
              itemStyle: { color: '#409EFF', borderRadius: [4, 4, 0, 0] }
            }]
          })
        }
      } catch (e) {}
    })

    return { overviewChart, popularChart }
  }
}
</script>
