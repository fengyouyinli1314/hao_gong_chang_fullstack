<template>
  <div ref="containerRef" class="warehouse-cad-map">
    <div v-if="!mapData" class="map-empty">地图数据待加载</div>
  </div>
</template>

<script setup lang="ts">
import Konva from 'konva'
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'

import type {
  DisplayMode,
  SelectedMapObject,
  TopologyEdge,
  TopologyNode,
  VisualBlock,
  WarehouseMap,
  Zone
} from '@/types/map'

interface RenderStats {
  visualBlocksDrawn: number
  nodesDrawn: number
  edgesDrawn: number
}

const props = defineProps<{
  mapData: WarehouseMap | null
  displayMode: DisplayMode
  layerVisible: Record<string, boolean>
}>()

const emit = defineEmits<{
  selected: [item: SelectedMapObject | null]
  rendered: [stats: RenderStats]
  renderError: [message: string]
}>()

const containerRef = ref<HTMLDivElement | null>(null)

let stage: Konva.Stage | null = null
let resizeObserver: ResizeObserver | null = null
let renderSerial = 0

const keyNodeIds = new Set([
  'INBOUND_01',
  'OUTBOUND_01',
  'REVIEW_01',
  'TRANSFER_01',
  'CTU_ENTRY_01',
  'CTU_EXIT_01'
])

const zoneLabels: Record<string, string> = {
  SHUTTLE_STORAGE_ZONE: '左侧四向车库',
  PALLETIZING_ZONE: '上方组盘区/缓存区',
  TRANSFER_ZONE: '拆盘机/缓存/交接区',
  DOUBLE_LAYER_CONVEYOR_ZONE: '双层输送线主干',
  CTU_STORAGE_ZONE: '右侧 CTU 库',
  U_CONVEYOR_ZONE: '下方倒 U 型输送线'
}

const zoneFill: Record<string, string> = {
  SHUTTLE_STORAGE_ZONE: 'rgba(0, 176, 80, 0.06)',
  PALLETIZING_ZONE: 'rgba(251, 146, 60, 0.08)',
  TRANSFER_ZONE: 'rgba(96, 165, 250, 0.08)',
  DOUBLE_LAYER_CONVEYOR_ZONE: 'rgba(34, 211, 238, 0.07)',
  CTU_STORAGE_ZONE: 'rgba(148, 163, 184, 0.08)',
  U_CONVEYOR_ZONE: 'rgba(16, 185, 129, 0.06)'
}

function isLayerVisible(layerId: string): boolean {
  return props.layerVisible[layerId] ?? true
}

function getContainerSize() {
  const container = containerRef.value
  return {
    width: Math.max(container?.clientWidth ?? 900, 320),
    height: Math.max(container?.clientHeight ?? 560, 320)
  }
}

async function renderMap() {
  const currentSerial = ++renderSerial
  await nextTick()
  if (currentSerial !== renderSerial) {
    return
  }
  const currentMap = props.mapData
  const container = containerRef.value
  if (!container) {
    emit('renderError', '地图容器不存在')
    return
  }
  if (!currentMap || currentMap.visual_blocks.length === 0) {
    destroyStage()
    return
  }

  try {
    destroyStage()
    const size = getContainerSize()
    stage = new Konva.Stage({
      container,
      width: size.width,
      height: size.height,
      draggable: true
    })
    stage.on('wheel', handleWheel)
    stage.on('click tap', (event) => {
      if (event.target === stage) {
        emit('selected', null)
      }
    })

    const zonesLayer = new Konva.Layer({ listening: true })
    const routeLayer = new Konva.Layer({ listening: true })
    const storageLayer = new Konva.Layer({ listening: true })
    const conveyorLayer = new Konva.Layer({ listening: true })
    const facilityLayer = new Konva.Layer({ listening: true })
    const edgeLayer = new Konva.Layer({ listening: props.displayMode === 'debug' })
    const nodeLayer = new Konva.Layer({ listening: true })
    const labelLayer = new Konva.Layer({ listening: false })

    if (isLayerVisible('zones')) {
      currentMap.zones.forEach((zone) => drawZone(zonesLayer, zone))
    }

    let visualBlocksDrawn = 0
    currentMap.visual_blocks.forEach((block) => {
      if (isVisualBlockVisible(block)) {
        drawVisualBlock(getVisualLayer(block, {
          routeLayer,
          storageLayer,
          conveyorLayer,
          facilityLayer
        }), block)
        visualBlocksDrawn += 1
      }
    })

    let edgesDrawn = 0
    let nodesDrawn = 0
    if (isLayerVisible('topology')) {
      const nodesById = new Map(currentMap.topology_nodes.map((item) => [item.id, item]))
      currentMap.topology_edges.forEach((item) => {
        if (drawTopologyEdge(edgeLayer, labelLayer, item, nodesById)) {
          edgesDrawn += 1
        }
      })
      currentMap.topology_nodes.forEach((item) => {
        if (drawTopologyNode(nodeLayer, labelLayer, item)) {
          nodesDrawn += 1
        }
      })
    }

    stage.add(zonesLayer)
    stage.add(routeLayer)
    stage.add(storageLayer)
    stage.add(conveyorLayer)
    stage.add(facilityLayer)
    stage.add(edgeLayer)
    stage.add(nodeLayer)
    stage.add(labelLayer)
    fitToView()
    stage.batchDraw()

    const stats = { visualBlocksDrawn, nodesDrawn, edgesDrawn }
    console.log('map rendered', stats)
    emit('rendered', stats)
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error)
    console.error('map render failed', error)
    emit('renderError', message)
  }
}

function destroyStage() {
  stage?.destroy()
  stage = null
}

function fitToView() {
  if (!stage || !props.mapData) {
    return
  }
  const size = getContainerSize()
  const bounds = getContentBounds(props.mapData)
  const boundsWidth = Math.max(bounds.maxX - bounds.minX, 1)
  const boundsHeight = Math.max(bounds.maxY - bounds.minY, 1)
  const scale = Math.min(size.width / boundsWidth, size.height / boundsHeight) * 0.94
  stage.scale({ x: scale, y: scale })
  stage.position({
    x: (size.width - boundsWidth * scale) / 2 - bounds.minX * scale,
    y: (size.height - boundsHeight * scale) / 2 - bounds.minY * scale
  })
  stage.batchDraw()
}

function getContentBounds(currentMap: WarehouseMap) {
  const points: Array<{ x: number; y: number }> = [
    { x: 0, y: 0 },
    { x: currentMap.meta.width, y: currentMap.meta.height }
  ]
  currentMap.zones.forEach((item) => {
    points.push({ x: item.x, y: item.y }, { x: item.x + item.width, y: item.y + item.height })
  })
  currentMap.visual_blocks.forEach((item) => {
    points.push({ x: item.x, y: item.y }, { x: item.x + item.width, y: item.y + item.height })
  })
  currentMap.topology_nodes.forEach((item) => {
    points.push({ x: item.x, y: item.y })
  })
  if (!points.length) {
    return { minX: 0, minY: 0, maxX: currentMap.meta.width, maxY: currentMap.meta.height }
  }
  const padding = 24
  return {
    minX: Math.min(...points.map((item) => item.x)) - padding,
    minY: Math.min(...points.map((item) => item.y)) - padding,
    maxX: Math.max(...points.map((item) => item.x)) + padding,
    maxY: Math.max(...points.map((item) => item.y)) + padding
  }
}

function isVisualBlockVisible(block: VisualBlock): boolean {
  if (block.type === 'shuttle_lift_route' && props.displayMode === 'demo') {
    return false
  }
  if (block.layer && props.layerVisible[block.layer] !== undefined) {
    return props.layerVisible[block.layer]
  }
  if (props.layerVisible[block.type] !== undefined) {
    return props.layerVisible[block.type]
  }
  return true
}

function getVisualLayer(
  block: VisualBlock,
  layers: {
    routeLayer: Konva.Layer
    storageLayer: Konva.Layer
    conveyorLayer: Konva.Layer
    facilityLayer: Konva.Layer
  }
) {
  if (
    block.type === 'shuttle_travel_route' ||
    block.type === 'shuttle_lift_route' ||
    block.type === 'ctu_travel_route'
  ) {
    return layers.routeLayer
  }
  if (block.type === 'shuttle_storage_goods' || block.type === 'ctu_rack_block') {
    return layers.storageLayer
  }
  if (
    block.type === 'conveyor_upper' ||
    block.type === 'conveyor_lower' ||
    block.type === 'conveyor_branch'
  ) {
    return layers.conveyorLayer
  }
  return layers.facilityLayer
}

function handleWheel(event: Konva.KonvaEventObject<WheelEvent>) {
  event.evt.preventDefault()
  if (!stage) {
    return
  }
  const pointer = stage.getPointerPosition()
  if (!pointer) {
    return
  }
  const oldScale = stage.scaleX()
  const scaleBy = 1.08
  const nextScale = event.evt.deltaY > 0 ? oldScale / scaleBy : oldScale * scaleBy
  const clampedScale = Math.max(0.2, Math.min(4, nextScale))
  const mousePointTo = {
    x: (pointer.x - stage.x()) / oldScale,
    y: (pointer.y - stage.y()) / oldScale
  }
  stage.scale({ x: clampedScale, y: clampedScale })
  stage.position({
    x: pointer.x - mousePointTo.x * clampedScale,
    y: pointer.y - mousePointTo.y * clampedScale
  })
  stage.batchDraw()
}

function drawZone(layer: Konva.Layer, zone: Zone) {
  const rect = new Konva.Rect({
    x: zone.x,
    y: zone.y,
    width: zone.width,
    height: zone.height,
    fill: zoneFill[zone.id] ?? 'rgba(148, 163, 184, 0.06)',
    stroke: zone.style.stroke,
    strokeWidth: 1.4,
    dash: [8, 5],
    listening: true
  })
  attachObjectEvents(rect, {
    id: zone.id,
    name: zoneLabels[zone.id] ?? zone.name,
    type: zone.type,
    category: 'zone',
    details: {
      id: zone.id,
      x: zone.x,
      y: zone.y,
      width: zone.width,
      height: zone.height
    }
  })
  layer.add(rect)

  const label = props.displayMode === 'debug'
    ? `${zone.id} (${zone.x}, ${zone.y}, ${zone.width}, ${zone.height})`
    : zoneLabels[zone.id] ?? zone.name
  layer.add(new Konva.Text({
    x: zone.x + 12,
    y: zone.y + 10,
    text: label,
    fill: '#dbeafe',
    fontSize: props.displayMode === 'debug' ? 13 : 20,
    fontFamily: 'Microsoft YaHei, Arial',
    listening: false
  }))
}

function drawVisualBlock(layer: Konva.Layer, block: VisualBlock) {
  const style = getVisualStyle(block)
  const shape = block.type === 'inbound_port' || block.type === 'outbound_port'
    ? new Konva.RegularPolygon({
        x: block.x + block.width / 2,
        y: block.y + block.height / 2,
        sides: 3,
        radius: Math.max(block.width, block.height) / 2,
        fill: style.fill,
        stroke: style.stroke,
        strokeWidth: style.strokeWidth,
        opacity: style.opacity,
        rotation: block.type === 'inbound_port' ? 0 : 180,
        listening: true
      })
    : new Konva.Rect({
        x: block.x,
        y: block.y,
        width: block.width,
        height: block.height,
        fill: style.fill,
        stroke: style.stroke,
        strokeWidth: style.strokeWidth,
        opacity: style.opacity,
        cornerRadius: style.cornerRadius,
        listening: true
      })

  attachObjectEvents(shape, {
    id: block.id,
    name: block.name,
    type: block.type,
    category: 'visual_block',
    details: {
      id: block.id,
      type: block.type,
      x: block.x,
      y: block.y,
      width: block.width,
      height: block.height,
      layer: block.layer,
      zone_id: block.zone_id ?? null
    }
  })
  layer.add(shape)
}

function drawTopologyEdge(
  layer: Konva.Layer,
  labelLayer: Konva.Layer,
  item: TopologyEdge,
  nodesById: Map<string, TopologyNode>
) {
  const source = nodesById.get(item.source)
  const target = nodesById.get(item.target)
  if (!source || !target) {
    return false
  }
  const stroke = getEdgeColor(item.layer)
  const opacity = props.displayMode === 'debug' ? 0.9 : 0.24
  const strokeWidth = props.displayMode === 'debug' ? 2 : 1
  const arrow = new Konva.Arrow({
    points: [source.x, source.y, target.x, target.y],
    stroke,
    fill: stroke,
    strokeWidth,
    opacity,
    pointerLength: props.displayMode === 'debug' ? 8 : 5,
    pointerWidth: props.displayMode === 'debug' ? 7 : 4,
    pointerAtBeginning: item.direction === 'bidirectional',
    listening: props.displayMode === 'debug'
  })
  attachObjectEvents(arrow, {
    id: item.id,
    name: item.id,
    type: item.type,
    category: 'topology_edge',
    details: {
      id: item.id,
      source: item.source,
      target: item.target,
      direction: item.direction,
      layer: item.layer,
      flow_type: item.flow_type,
      capacity: item.capacity,
      speed_limit: item.speed_limit,
      deadlock_relevant: item.deadlock_relevant
    }
  })
  layer.add(arrow)

  if (props.displayMode === 'debug') {
    labelLayer.add(new Konva.Text({
      x: (source.x + target.x) / 2 + 4,
      y: (source.y + target.y) / 2 + 4,
      text: `${item.id}\n${item.layer}/${item.flow_type}`,
      fill: '#94a3b8',
      fontSize: 8,
      fontFamily: 'Arial',
      listening: false
    }))
  }
  return true
}

function drawTopologyNode(layer: Konva.Layer, labelLayer: Konva.Layer, item: TopologyNode) {
  const isKey = keyNodeIds.has(item.id)
  if (props.displayMode === 'demo' && !isKey) {
    return false
  }

  const radius = isKey ? 7 : 4
  const circle = new Konva.Circle({
    x: item.x,
    y: item.y,
    radius,
    fill: getNodeFill(item.type),
    stroke: item.deadlock_relevant ? '#f8fafc' : '#64748b',
    strokeWidth: item.deadlock_relevant ? 1.8 : 1,
    opacity: props.displayMode === 'debug' ? 0.95 : 0.85,
    listening: true
  })
  attachObjectEvents(circle, {
    id: item.id,
    name: item.name,
    type: item.type,
    category: 'topology_node',
    details: {
      id: item.id,
      name: item.name,
      type: item.type,
      x: item.x,
      y: item.y,
      zone_id: item.zone_id,
      capacity: item.capacity,
      status: item.status,
      deadlock_relevant: item.deadlock_relevant,
      allowed_vehicle_types: item.allowed_vehicle_types
    }
  })
  layer.add(circle)

  if (props.displayMode === 'debug' || isKey) {
    labelLayer.add(new Konva.Text({
      x: item.x + 8,
      y: item.y - 8,
      text: props.displayMode === 'debug' ? item.id : getKeyNodeLabel(item.id),
      fill: props.displayMode === 'debug' ? '#f8fafc' : '#dbeafe',
      fontSize: props.displayMode === 'debug' ? 9 : 12,
      fontFamily: 'Microsoft YaHei, Arial',
      listening: false
    }))
  }
  return true
}

function attachObjectEvents(shape: Konva.Shape, item: SelectedMapObject) {
  const initialOpacity = shape.opacity()
  shape.on('mouseenter', () => {
    const container = stage?.container()
    if (container) {
      container.style.cursor = 'pointer'
    }
    shape.opacity(Math.min(1, initialOpacity + 0.22))
    shape.getLayer()?.batchDraw()
  })
  shape.on('mouseleave', () => {
    const container = stage?.container()
    if (container) {
      container.style.cursor = 'grab'
    }
    shape.opacity(initialOpacity)
    shape.getLayer()?.batchDraw()
  })
  shape.on('click tap', (event) => {
    event.cancelBubble = true
    emit('selected', item)
  })
}

function getVisualStyle(block: VisualBlock) {
  const base = {
    fill: block.fill || '#94a3b8',
    stroke: block.stroke || '#475569',
    strokeWidth: 1,
    opacity: block.opacity ?? 0.9,
    cornerRadius: 0
  }
  const styles: Record<string, Partial<typeof base>> = {
    shuttle_storage_goods: { fill: '#d92f2f', stroke: '#801919', opacity: 0.9 },
    shuttle_travel_route: { fill: '#00b050', stroke: '#00843d', opacity: 0.86 },
    shuttle_lift_route: { fill: '#16a34a', stroke: '#166534', opacity: 0.42 },
    ctu_rack_block: { fill: '#9ca3af', stroke: '#6b7280', opacity: 0.92 },
    ctu_travel_route: { fill: '#00b050', stroke: '#00843d', opacity: 0.82 },
    palletizing_slot: { fill: '#fb923c', stroke: '#c2410c', opacity: 0.9 },
    depalletizer: { fill: '#b45309', stroke: '#facc15', strokeWidth: 1.4, opacity: 0.95 },
    buffer: { fill: '#60a5fa', stroke: '#2563eb', opacity: 0.92 },
    conveyor_upper: { fill: '#22d3ee', stroke: '#0891b2', opacity: 0.94 },
    conveyor_lower: { fill: '#a78bfa', stroke: '#7c3aed', opacity: 0.94 },
    conveyor_branch: { fill: '#64748b', stroke: '#334155', opacity: 0.9 },
    inbound_port: { fill: '#3b82f6', stroke: '#bfdbfe', opacity: 0.95 },
    outbound_port: { fill: '#2563eb', stroke: '#dbeafe', opacity: 0.95 },
    review_lane: { fill: '#14b8a6', stroke: '#99f6e4', opacity: 0.92 }
  }
  if (!styles[block.type]) {
    console.warn('unknown visual block type', block.type, block.id)
  }
  return { ...base, ...styles[block.type] }
}

function getEdgeColor(layer: string) {
  const colors: Record<string, string> = {
    upper: '#22d3ee',
    lower: '#a78bfa',
    ground: '#475569',
    none: '#94a3b8'
  }
  return colors[layer] ?? '#64748b'
}

function getNodeFill(type: string) {
  if (type.includes('ctu')) return '#38bdf8'
  if (type.includes('shuttle')) return '#22c55e'
  if (type.includes('conveyor')) return '#f59e0b'
  if (type.includes('review')) return '#14b8a6'
  return '#e2e8f0'
}

function getKeyNodeLabel(id: string) {
  const labels: Record<string, string> = {
    INBOUND_01: '入库口',
    OUTBOUND_01: '出库口',
    REVIEW_01: '人工复核',
    TRANSFER_01: '交接区',
    CTU_ENTRY_01: 'CTU 入口',
    CTU_EXIT_01: 'CTU 出口'
  }
  return labels[id] ?? id
}

onMounted(async () => {
  await nextTick()
  resizeObserver = new ResizeObserver(() => {
    if (!stage) return
    const size = getContainerSize()
    stage.size(size)
    fitToView()
  })
  if (containerRef.value) {
    resizeObserver.observe(containerRef.value)
  }
  await renderMap()
})

watch(
  () => [props.mapData, props.displayMode, props.layerVisible],
  () => {
    void renderMap()
  },
  { deep: true }
)

onBeforeUnmount(() => {
  resizeObserver?.disconnect()
  destroyStage()
})

defineExpose({
  fitToView
})
</script>

<style scoped>
.warehouse-cad-map {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 560px;
  overflow: hidden;
  border: 1px solid #263744;
  background:
    linear-gradient(rgba(148, 163, 184, 0.08) 1px, transparent 1px),
    linear-gradient(90deg, rgba(148, 163, 184, 0.08) 1px, transparent 1px),
    #0f1720;
  background-size: 24px 24px;
  cursor: grab;
}

.warehouse-cad-map:active {
  cursor: grabbing;
}

.map-empty {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #cbd5e1;
  font-size: 15px;
}
</style>
