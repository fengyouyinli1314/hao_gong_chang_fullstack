<template>
  <section class="map-page">
    <header class="map-header">
      <div>
        <h2>仓库智能调度仿真平台</h2>
        <p>{{ mapData?.meta.name ?? 'CAD 风格仿真地图' }}</p>
      </div>
      <div class="toolbar">
        <el-segmented v-model="displayMode" :options="modeOptions" />
        <el-button @click="resetView">重置视图</el-button>
        <el-button type="primary" :loading="loading" @click="loadPageData">刷新地图</el-button>
        <el-tag :type="backendConnected ? 'success' : 'danger'" effect="plain">
          {{ backendConnected ? '后端已连接' : '后端未连接' }}
        </el-tag>
        <el-tag :type="mapLoaded ? 'success' : 'danger'" effect="plain">
          current {{ currentStatus }}
        </el-tag>
        <el-tag :type="summaryLoaded ? 'success' : 'warning'" effect="plain">
          summary {{ summaryStatus }}
        </el-tag>
        <el-tag :type="mapRenderReady ? 'success' : 'warning'" effect="plain">
          render {{ mapRenderReady ? 'ready' : '-' }}
        </el-tag>
      </div>
    </header>

    <div class="alerts">
      <el-alert
        v-if="backendError"
        :title="backendError"
        type="error"
        show-icon
        :closable="false"
      />
      <el-alert
        v-if="mapError"
        :title="mapError"
        type="error"
        show-icon
        :closable="false"
      />
      <el-alert
        v-if="summaryError"
        :title="summaryError"
        type="warning"
        show-icon
        :closable="false"
      />
    </div>

    <div class="map-workspace">
      <main class="map-canvas-panel">
        <WarehouseCadMap
          ref="cadMapRef"
          :map-data="mapData"
          :display-mode="displayMode"
          :layer-visible="layerVisible"
          @selected="selectedObject = $event"
          @rendered="handleMapRendered"
          @render-error="handleMapRenderError"
        />
      </main>

      <aside class="map-side-panel">
        <section class="panel-section">
          <div class="section-title">地图统计</div>
          <dl class="stat-grid">
            <template v-for="item in statItems" :key="item.label">
              <dt>{{ item.label }}</dt>
              <dd>{{ item.value }}</dd>
            </template>
          </dl>
        </section>

        <section class="panel-section">
          <div class="section-title">图层显示</div>
          <div class="layer-list">
            <label v-for="layer in layersForPanel" :key="layer.id" class="layer-row">
              <span>{{ layer.name }}</span>
              <el-switch v-model="layerVisible[layer.id]" size="small" />
            </label>
          </div>
        </section>

        <section class="panel-section">
          <div class="section-title">对象信息</div>
          <div v-if="selectedObject" class="object-detail">
            <strong>{{ selectedObject.name }}</strong>
            <span>{{ selectedObject.category }} / {{ selectedObject.type }}</span>
            <dl>
              <template v-for="[key, value] in selectedDetails" :key="key">
                <dt>{{ key }}</dt>
                <dd>{{ formatValue(value) }}</dd>
              </template>
            </dl>
          </div>
          <el-empty v-else description="未选择对象" :image-size="64" />
        </section>

        <el-collapse class="debug-panel">
          <el-collapse-item title="前端调试信息" name="debug">
            <dl class="debug-grid">
              <template v-for="[key, value] in debugRows" :key="key">
                <dt>{{ key }}</dt>
                <dd>{{ formatDebugValue(value) }}</dd>
              </template>
            </dl>
            <pre class="summary-json">{{ summaryRawJson }}</pre>
          </el-collapse-item>
        </el-collapse>
      </aside>
    </div>

    <footer class="map-note">
      该图为基于 CAD 截图抽象的调度拓扑图，用于离线仿真验证，不是 1:1 CAD 复刻；当前数据为演示数据，不连接真实 WMS/RCS/WCS，不控制现场设备。
    </footer>
  </section>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { getCurrentMap, getHealth, getMapSummary } from '@/api/mapApi'
import WarehouseCadMap from '@/components/map/WarehouseCadMap.vue'
import type {
  DisplayMode,
  LayerConfig,
  MapSummary,
  SelectedMapObject,
  WarehouseMap
} from '@/types/map'

interface RenderStats {
  visualBlocksDrawn: number
  nodesDrawn: number
  edgesDrawn: number
}

const defaultLayers: LayerConfig[] = [
  { id: 'zones', name: 'Zones', visible_by_default: true, debug_only: false, z_index: 10 },
  { id: 'shuttle_storage', name: 'Shuttle Storage', visible_by_default: true, debug_only: false, z_index: 20 },
  { id: 'shuttle_routes', name: 'Shuttle Routes', visible_by_default: true, debug_only: false, z_index: 30 },
  { id: 'transfer', name: 'Transfer', visible_by_default: true, debug_only: false, z_index: 40 },
  { id: 'conveyor_upper', name: 'Conveyor Upper', visible_by_default: true, debug_only: false, z_index: 50 },
  { id: 'conveyor_lower', name: 'Conveyor Lower', visible_by_default: true, debug_only: false, z_index: 60 },
  { id: 'ctu_storage', name: 'CTU Storage', visible_by_default: true, debug_only: false, z_index: 70 },
  { id: 'ctu_routes', name: 'CTU Routes', visible_by_default: true, debug_only: false, z_index: 80 },
  { id: 'devices', name: 'Devices', visible_by_default: true, debug_only: false, z_index: 90 },
  { id: 'topology', name: 'Topology', visible_by_default: true, debug_only: false, z_index: 100 },
  { id: 'labels', name: 'Labels', visible_by_default: true, debug_only: false, z_index: 110 }
]

const displayMode = ref<DisplayMode>('demo')
const modeOptions = [
  { label: '演示模式', value: 'demo' },
  { label: '调试模式', value: 'debug' }
]
const mapData = ref<WarehouseMap | null>(null)
const mapSummary = ref<MapSummary | null>(null)
const layerVisible = ref<Record<string, boolean>>(createDefaultLayerVisible())
const selectedObject = ref<SelectedMapObject | null>(null)
const loading = ref(false)
const backendConnected = ref(false)
const mapLoaded = ref(false)
const summaryLoaded = ref(false)
const mapRenderReady = ref(false)
const backendError = ref('')
const mapError = ref('')
const summaryError = ref('')
const healthStatus = ref('-')
const currentStatus = ref('-')
const summaryStatus = ref('-')
const renderStats = ref<RenderStats>({
  visualBlocksDrawn: 0,
  nodesDrawn: 0,
  edgesDrawn: 0
})
const cadMapRef = ref<InstanceType<typeof WarehouseCadMap> | null>(null)

const layersForPanel = computed<LayerConfig[]>(() => {
  return mapData.value?.layers.length ? mapData.value.layers : defaultLayers
})

const selectedDetails = computed(() => Object.entries(selectedObject.value?.details ?? {}))

const summaryFromMap = computed(() => buildSummaryFromMap())

const statItems = computed(() => {
  const summary = mapSummary.value
  return [
    { label: '四向车货位', value: summary?.shuttle_storage_goods_count ?? summaryFromMap.value.shuttle_storage_goods_count },
    { label: '四向车路线', value: (summary?.shuttle_route_count ?? summaryFromMap.value.shuttle_route_count) + (summary?.shuttle_lift_route_count ?? summaryFromMap.value.shuttle_lift_route_count) },
    { label: 'CTU 货架', value: summary?.ctu_rack_count ?? summaryFromMap.value.ctu_rack_count },
    { label: 'CTU 路线', value: summary?.ctu_route_count ?? summaryFromMap.value.ctu_route_count },
    { label: '上层输送线', value: summary?.conveyor_upper_count ?? summaryFromMap.value.conveyor_upper_count },
    { label: '下层输送线', value: summary?.conveyor_lower_count ?? summaryFromMap.value.conveyor_lower_count },
    { label: '接驳支线', value: summary?.conveyor_branch_count ?? summaryFromMap.value.conveyor_branch_count },
    { label: '拓扑节点', value: summary?.topology_node_count ?? summaryFromMap.value.topology_node_count },
    { label: '拓扑边', value: summary?.topology_edge_count ?? summaryFromMap.value.topology_edge_count },
    { label: '死锁资源', value: summary?.deadlock_relevant_resource_count ?? summaryFromMap.value.deadlock_relevant_resource_count }
  ]
})

const debugRows = computed(() => {
  const currentMap = mapData.value
  return [
    ['backendConnected', backendConnected.value],
    ['mapLoaded', mapLoaded.value],
    ['summaryLoaded', summaryLoaded.value],
    ['mapRenderReady', mapRenderReady.value],
    ['healthStatus', healthStatus.value],
    ['currentStatus', currentStatus.value],
    ['summaryStatus', summaryStatus.value],
    ['zones.length', currentMap?.zones.length ?? 0],
    ['visual_blocks.length', currentMap?.visual_blocks.length ?? 0],
    ['topology_nodes.length', currentMap?.topology_nodes.length ?? 0],
    ['topology_edges.length', currentMap?.topology_edges.length ?? 0],
    ['devices.length', currentMap?.devices.length ?? 0],
    ['simulation_resources.length', currentMap?.simulation_resources.length ?? 0],
    ['visual block 前 3 个 type', currentMap?.visual_blocks.slice(0, 3).map((item) => item.type) ?? []],
    ['visualBlocksDrawn', renderStats.value.visualBlocksDrawn],
    ['nodesDrawn', renderStats.value.nodesDrawn],
    ['edgesDrawn', renderStats.value.edgesDrawn]
  ] as Array<[string, unknown]>
})

const summaryRawJson = computed(() => {
  return JSON.stringify(mapSummary.value, null, 2)
})

function createDefaultLayerVisible() {
  return Object.fromEntries(defaultLayers.map((layer) => [layer.id, true]))
}

async function loadPageData() {
  loading.value = true
  clearErrors()
  healthStatus.value = 'loading'
  currentStatus.value = 'loading'
  summaryStatus.value = 'loading'
  mapRenderReady.value = false
  try {
    await Promise.allSettled([
      loadHealth(),
      loadCurrentMap(),
      loadSummary()
    ])
  } finally {
    loading.value = false
  }
}

async function loadHealth() {
  try {
    const health = await getHealth()
    backendConnected.value = true
    backendError.value = ''
    healthStatus.value = health.status || 'ok'
  } catch (error) {
    backendConnected.value = false
    healthStatus.value = 'error'
    backendError.value = '后端服务未连接，请先启动 FastAPI 服务。'
    console.error('health check failed', error)
  }
}

async function loadCurrentMap() {
  try {
    const currentMap = await getCurrentMap()
    validateMap(currentMap)
    mapData.value = currentMap
    mapLoaded.value = true
    currentStatus.value = '200'
    mapError.value = ''
    selectedObject.value = null
    mapRenderReady.value = false
    renderStats.value = { visualBlocksDrawn: 0, nodesDrawn: 0, edgesDrawn: 0 }
    layerVisible.value = createLayerVisible(currentMap.layers, currentMap)
    await nextTick()
    console.log('mapData loaded', {
      zones: currentMap.zones.length,
      visual_blocks: currentMap.visual_blocks.length,
      topology_nodes: currentMap.topology_nodes.length,
      topology_edges: currentMap.topology_edges.length,
      devices: currentMap.devices.length,
      simulation_resources: currentMap.simulation_resources.length
    })
  } catch (error) {
    mapData.value = null
    mapLoaded.value = false
    currentStatus.value = 'error'
    mapRenderReady.value = false
    mapError.value = '地图数据加载失败，请检查 /api/maps/current。'
    console.error('map load failed', error)
    ElMessage.error(mapError.value)
  }
}

async function loadSummary() {
  try {
    const summary = await getMapSummary()
    mapSummary.value = summary
    summaryLoaded.value = true
    summaryStatus.value = '200'
    summaryError.value = ''
  } catch (error) {
    mapSummary.value = null
    summaryLoaded.value = false
    summaryStatus.value = 'error'
    summaryError.value = '统计数据加载失败，请检查 /api/maps/summary。'
    console.error('summary load failed', error)
    ElMessage.warning(summaryError.value)
  }
}

function validateMap(currentMap: WarehouseMap) {
  if (
    !currentMap ||
    !currentMap.meta ||
    !Array.isArray(currentMap.zones) ||
    !Array.isArray(currentMap.visual_blocks) ||
    !Array.isArray(currentMap.topology_nodes) ||
    !Array.isArray(currentMap.topology_edges) ||
    !Array.isArray(currentMap.devices) ||
    !Array.isArray(currentMap.simulation_resources) ||
    !Array.isArray(currentMap.layers)
  ) {
    throw new Error('地图数据结构异常')
  }
}

function createLayerVisible(layers: LayerConfig[], currentMap?: WarehouseMap) {
  const next = createDefaultLayerVisible()
  for (const layer of layers) {
    next[layer.id] = true
  }
  for (const block of currentMap?.visual_blocks ?? []) {
    if (block.layer) {
      next[block.layer] = true
    }
  }
  next.topology = next.topology ?? true
  next.zones = next.zones ?? true
  return next
}

function buildSummaryFromMap() {
  const currentMap = mapData.value
  if (!currentMap) {
    return {
      shuttle_storage_goods_count: 0,
      shuttle_route_count: 0,
      shuttle_lift_route_count: 0,
      ctu_rack_count: 0,
      ctu_route_count: 0,
      conveyor_upper_count: 0,
      conveyor_lower_count: 0,
      conveyor_branch_count: 0,
      topology_node_count: 0,
      topology_edge_count: 0,
      deadlock_relevant_resource_count: 0
    }
  }
  const countBlocks = (type: string) => currentMap.visual_blocks.filter((item) => item.type === type).length
  return {
    shuttle_storage_goods_count: countBlocks('shuttle_storage_goods'),
    shuttle_route_count: countBlocks('shuttle_travel_route'),
    shuttle_lift_route_count: countBlocks('shuttle_lift_route'),
    ctu_rack_count: countBlocks('ctu_rack_block'),
    ctu_route_count: countBlocks('ctu_travel_route'),
    conveyor_upper_count: countBlocks('conveyor_upper'),
    conveyor_lower_count: countBlocks('conveyor_lower'),
    conveyor_branch_count: countBlocks('conveyor_branch'),
    topology_node_count: currentMap.topology_nodes.length,
    topology_edge_count: currentMap.topology_edges.length,
    deadlock_relevant_resource_count: currentMap.simulation_resources.filter((item) => item.deadlock_relevant).length
  }
}

function handleMapRendered(stats: RenderStats) {
  mapRenderReady.value = true
  mapError.value = ''
  renderStats.value = stats
}

function handleMapRenderError(message: string) {
  mapRenderReady.value = false
  mapError.value = `地图绘制失败：${message}`
  ElMessage.error(mapError.value)
}

function resetView() {
  cadMapRef.value?.fitToView()
}

function clearErrors() {
  backendError.value = ''
  mapError.value = ''
  summaryError.value = ''
}

function formatValue(value: unknown) {
  if (Array.isArray(value)) {
    return value.join(', ')
  }
  if (value === null || value === undefined || value === '') {
    return '-'
  }
  return String(value)
}

function formatDebugValue(value: unknown) {
  if (Array.isArray(value)) {
    return value.join(', ')
  }
  return String(value)
}

onMounted(() => {
  void loadPageData()
})
</script>

<style scoped>
.map-page {
  min-height: calc(100vh - 104px);
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.map-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  min-height: 52px;
}

.map-header h2 {
  margin: 0;
  font-size: 20px;
  line-height: 1.35;
}

.map-header p {
  margin: 3px 0 0;
  color: #667085;
  font-size: 13px;
}

.toolbar {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
  flex-wrap: wrap;
}

.alerts {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.map-workspace {
  flex: 1;
  min-height: 640px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) 300px;
  gap: 12px;
}

.map-canvas-panel {
  min-width: 0;
  min-height: 640px;
}

.map-side-panel {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.panel-section,
.debug-panel {
  border: 1px solid #d9e2ec;
  background: #ffffff;
  padding: 12px;
}

.section-title {
  margin-bottom: 10px;
  color: #101828;
  font-size: 14px;
  font-weight: 700;
}

.stat-grid,
.object-detail dl,
.debug-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 7px 12px;
  margin: 0;
}

.stat-grid dt,
.object-detail dt,
.debug-grid dt {
  color: #667085;
  font-size: 12px;
}

.stat-grid dd,
.object-detail dd,
.debug-grid dd {
  margin: 0;
  color: #111827;
  font-size: 12px;
  font-weight: 700;
  text-align: right;
  word-break: break-all;
}

.layer-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.layer-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  color: #344054;
  font-size: 12px;
}

.object-detail {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.object-detail strong {
  color: #111827;
  font-size: 14px;
}

.object-detail span {
  color: #667085;
  font-size: 12px;
}

.summary-json {
  max-height: 220px;
  overflow: auto;
  margin: 12px 0 0;
  padding: 8px;
  background: #0f1720;
  color: #dbeafe;
  font-size: 11px;
}

.map-note {
  border: 1px solid #d9e2ec;
  background: #ffffff;
  padding: 10px 12px;
  color: #667085;
  font-size: 12px;
  line-height: 1.6;
}

@media (max-width: 1100px) {
  .map-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .toolbar {
    justify-content: flex-start;
  }

  .map-workspace {
    grid-template-columns: 1fr;
  }
}
</style>
