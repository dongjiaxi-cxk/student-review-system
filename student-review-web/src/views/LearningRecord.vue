<template>
  <div>
    <h3 style="margin-bottom: 20px;">📈 学习记录</h3>

    <el-row :gutter="20" style="margin-bottom: 20px;">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span style="font-weight:bold;">每日答题趋势</span></template>
          <div ref="dailyChart" style="height: 300px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span style="font-weight:bold;">正确率趋势</span></template>
          <div ref="accuracyChart" style="height: 300px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="hover">
      <template #header><span style="font-weight:bold;">答题记录</span></template>
      <el-table :data="records" stripe>
        <el-table-column prop="question_id" label="题目ID" width="80" />
        <el-table-column prop="user_answer" label="你的答案" width="120" />
        <el-table-column prop="is_correct" label="结果" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_correct ? 'success' : 'danger'" size="small">{{ row.is_correct ? '正确' : '错误' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="时间" />
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted, nextTick } from 'vue'
import { getLearningTrend } from '../api/statistics'
import { getAnswerRecords } from '../api/question'
import * as echarts from 'echarts'

export default {
  name: 'LearningRecord',
  setup() {
    const records = ref([])
    const dailyChart = ref(null)
    const accuracyChart = ref(null)

    onMounted(async () => {
      try { records.value = await getAnswerRecords() } catch (e) {}
      try {
        const trend = await getLearningTrend(14)
        await nextTick()
        if (dailyChart.value) {
          const chart = echarts.init(dailyChart.value)
          chart.setOption({
            tooltip: { trigger: 'axis' },
            xAxis: { type: 'category', data: trend.map(t => t.date.slice(5)) },
            yAxis: { type: 'value' },
            series: [
              { name: '答题数', type: 'bar', data: trend.map(t => t.total), itemStyle: { color: '#409EFF' } },
              { name: '正确数', type: 'bar', data: trend.map(t => t.correct), itemStyle: { color: '#67C23A' } }
            ]
          })
        }
        if (accuracyChart.value) {
          const chart = echarts.init(accuracyChart.value)
          chart.setOption({
            tooltip: { trigger: 'axis', formatter: '{b}<br/>{a}: {c}%' },
            xAxis: { type: 'category', data: trend.map(t => t.date.slice(5)) },
            yAxis: { type: 'value', max: 100, axisLabel: { formatter: '{value}%' } },
            series: [{
              name: '正确率', type: 'line', data: trend.map(t => t.accuracy),
              smooth: true, areaStyle: { color: 'rgba(230,162,60,0.2)' },
              itemStyle: { color: '#E6A23C' }
            }]
          })
        }
      } catch (e) {}
    })

    return { records, dailyChart, accuracyChart }
  }
}
</script>
