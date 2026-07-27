import type { RouteRecordRaw } from 'vue-router'

import ExceptionEventView from '@/views/ExceptionEventView.vue'
import MetricsDashboardView from '@/views/MetricsDashboardView.vue'
import ReportExportView from '@/views/ReportExportView.vue'
import ScenarioView from '@/views/ScenarioView.vue'
import SimulationMapView from '@/views/SimulationMapView.vue'
import StrategyCompareView from '@/views/StrategyCompareView.vue'
import SystemBoundaryView from '@/views/SystemBoundaryView.vue'

export const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'simulation-map',
    component: SimulationMapView,
    meta: { title: '仿真地图' }
  },
  {
    path: '/map',
    name: 'simulation-map-alias',
    component: SimulationMapView,
    meta: { title: '仿真地图' }
  },
  {
    path: '/scenarios',
    name: 'scenarios',
    component: ScenarioView,
    meta: { title: '仿真场景' }
  },
  {
    path: '/strategies',
    name: 'strategies',
    component: StrategyCompareView,
    meta: { title: '策略对比' }
  },
  {
    path: '/events',
    name: 'events',
    component: ExceptionEventView,
    meta: { title: '异常事件' }
  },
  {
    path: '/metrics',
    name: 'metrics',
    component: MetricsDashboardView,
    meta: { title: '指标看板' }
  },
  {
    path: '/reports',
    name: 'reports',
    component: ReportExportView,
    meta: { title: '报表导出' }
  },
  {
    path: '/system',
    name: 'system',
    component: SystemBoundaryView,
    meta: { title: '系统说明' }
  }
]
