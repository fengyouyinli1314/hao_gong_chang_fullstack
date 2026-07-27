# 仓库智能调度仿真平台重构规划

## 1. 重构目标

本项目是一个前后端分离的“仓库智能调度仿真平台”离线仿真原型，用于演示仓库 CAD 风格布局、调度路径、资源占用、死锁风险、策略对比、异常事件和指标报表。

系统边界必须保持清晰：本系统不连接真实 WMS/RCS/WCS，不控制现场设备，不下发真实生产任务，不承诺真实生产效率提升。

最新 CAD 结构理解：

- 左侧大面积红色/绿色区域是四向车库 / 密集存储区，不是 CTU 库。
- 右侧大面积灰色货架区域是 CTU 库。
- 中间连接左侧四向车库和右侧 CTU 库的是双层输送线系统。
- 双层输送线不能按单线建模，需要区分 `upper` 和 `lower`，并通过 `layer`、`flow_type`、`direction` 表达物流方向和资源约束。
- 左侧四向车库内部需要路径分配建模，用于后续防止四向车死锁。
- 右侧 CTU 库内部也需要建模，因为 CTU 在右侧库区内同样可能发生路径冲突和死锁。

核心技术目标：

- 后端使用 FastAPI。
- 前端使用 Vue3 + Vite + TypeScript。
- UI 使用 Element Plus。
- 首页就是 CAD 风格仿真地图，主地图使用 Canvas/Konva.js 绘制。
- 地图数据由后端 API 返回，前端负责渲染和交互。
- 数据先使用根目录 `data/` 下的 JSON/CSV 文件保存。
- 当前阶段不使用 MySQL、Redis、Kafka、MQTT、Docker。
- 支持演示模式和调试模式，为后续扩展仿真、策略对比、异常事件、报表导出预留边界。

## 2. 技术架构

```text
Vue3 + Vite + TypeScript + Element Plus + Konva.js
        |
        | REST API
        v
FastAPI + Pydantic
        |
        v
data/ JSON/CSV
```

前端职责：

- 调用后端 API 获取地图、场景、策略、异常、指标、报表等离线仿真数据。
- 使用 Konva.js 在 Canvas 上绘制 CAD 风格地图。
- 根据 `zones`、`visual_blocks`、`topology_nodes`、`topology_edges`、`devices`、`layers`、`simulation_resources` 渲染和调试地图。
- 演示模式默认只显示大区域名称和少量关键状态。
- 调试模式显示节点、边、ID、坐标、资源类型、方向、层级、流向和死锁相关标记。

后端职责：

- 提供 `/api/health` 健康检查接口。
- 提供地图数据 API，读取根目录 `data/maps/cad_map_v3.json`。
- 提供地图统计 API，输出区域、展示块、拓扑节点、拓扑边、设备、仿真资源等统计信息。
- 使用 Pydantic 定义统一地图模型，避免前后端字段漂移。
- 只做离线仿真数据服务，不接入真实设备系统。

## 3. 前端目录结构

```text
frontend/
  package.json
  vite.config.ts
  tsconfig.json
  index.html
  src/
    main.ts
    App.vue
    router/
      index.ts
      routes.ts
    api/
      http.ts
      map.ts
      scenarios.ts
      strategies.ts
      events.ts
      metrics.ts
      reports.ts
      system.ts
    layouts/
      MainLayout.vue
    views/
      SimulationMapView.vue
      ScenarioView.vue
      StrategyCompareView.vue
      ExceptionEventView.vue
      MetricsDashboardView.vue
      ReportExportView.vue
      SystemBoundaryView.vue
    components/
      map/
        WarehouseMap.vue
        MapToolbar.vue
        MapLayerPanel.vue
        MapLegend.vue
        MapDebugPanel.vue
        ZoneLabelLayer.vue
        VisualBlockLayer.vue
        DeviceLayer.vue
        TopologyNodeLayer.vue
        TopologyEdgeLayer.vue
        SimulationResourceLayer.vue
      common/
        PageHeader.vue
        EmptyState.vue
    stores/
      mapStore.ts
      simulationStore.ts
    types/
      map.ts
      scenario.ts
      strategy.ts
      event.ts
      metric.ts
      report.ts
    utils/
      mapTransform.ts
      colorPalette.ts
      geometry.ts
```

目录设计原则：

- `SimulationMapView.vue` 是首页，系统打开后直接展示 CAD 风格仿真地图。
- 其他功能放到独立菜单页面，不挤占首页地图主视觉。
- 地图组件只负责绘制和交互，不在前端硬编码仓库结构。
- `types/map.ts` 与后端地图模型保持统一字段。

## 4. 后端目录结构

```text
backend/
  pyproject.toml
  requirements.txt
  app/
    main.py
    core/
      config.py
      paths.py
    api/
      router.py
      routes/
        health.py
        maps.py
        scenarios.py
        strategies.py
        events.py
        metrics.py
        reports.py
        system.py
    schemas/
      map.py
      scenario.py
      strategy.py
      event.py
      metric.py
      report.py
    services/
      map_service.py
      scenario_service.py
      strategy_service.py
      event_service.py
      metric_service.py
      report_service.py
    repositories/
      json_repository.py
      csv_repository.py
  tests/
    test_health_api.py
    test_map_api.py
    test_schema_contracts.py

scripts/
  generate_cad_map_v3.py
  start_backend.bat
  start_frontend.bat

data/
  maps/
    cad_map_v3.json
  scenarios/
  simulations/
  exports/
```

数据目录原则：

- 主要数据统一放在项目根目录 `data/`，不要放到 `backend/app/data/`。
- 后端通过配置读取根目录 `data`。
- `scripts/generate_cad_map_v3.py` 后续用于参数化生成 `data/maps/cad_map_v3.json`。

## 5. 地图数据模型

地图顶层结构统一为以下字段：

- `meta`
- `zones`
- `visual_blocks`
- `topology_nodes`
- `topology_edges`
- `devices`
- `layers`
- `simulation_resources`

不再使用 `regions`、`nodes`、`edges`、`storage_slots`、`conveyors`、`racks`、`ports` 作为主要字段。旧概念如需保留，必须映射到上面的统一结构中。

### 5.1 总体结构

```json
{
  "meta": {
    "map_id": "cad_map_v3",
    "name": "仓库 CAD 风格仿真地图",
    "version": "0.2.0",
    "width": 1800,
    "height": 1000,
    "description": "离线仿真原型地图，不连接真实设备系统"
  },
  "zones": [],
  "visual_blocks": [],
  "topology_nodes": [],
  "topology_edges": [],
  "devices": [],
  "layers": [],
  "simulation_resources": []
}
```

### 5.2 zones

`zones` 表示大区域，用于绘制区域边界、区域名称和做对象归属。

必须包含：

- `SHUTTLE_STORAGE_ZONE`：左侧四向车库。
- `PALLETIZING_ZONE`：上方组盘区/缓存区。
- `TRANSFER_ZONE`：拆盘机/缓存/交接区。
- `DOUBLE_LAYER_CONVEYOR_ZONE`：双层输送线主干。
- `CTU_STORAGE_ZONE`：右侧 CTU 库。
- `U_CONVEYOR_ZONE`：下方倒 U 型输送线。

示例：

```json
{
  "id": "SHUTTLE_STORAGE_ZONE",
  "name": "左侧四向车库",
  "type": "shuttle_storage",
  "x": 60,
  "y": 330,
  "width": 720,
  "height": 520,
  "label_visible_in_demo": true,
  "style": {
    "stroke": "#4ade80",
    "fill": "transparent",
    "opacity": 1
  }
}
```

### 5.3 visual_blocks

`visual_blocks` 表示纯展示元素，不一定参与仿真计算。首页 CAD 地图的大部分视觉细节由它承载。

至少包含以下类型：

- `shuttle_storage_goods`：左侧四向车库存储货位，红色。
- `shuttle_travel_route`：左侧四向车库通行路线，绿色。
- `shuttle_lift_route`：左侧四向车库提升机/升降通道，绿色或黄色。
- `ctu_rack_block`：右侧 CTU 货架/料箱货位，灰色。
- `ctu_travel_route`：右侧 CTU 通行路线，绿色。
- `palletizing_slot`：上方组盘位，橙色。
- `depalletizer`：拆盘机。
- `buffer`：缓存位。
- `conveyor_upper`：双层输送线上层。
- `conveyor_lower`：双层输送线下层。
- `conveyor_branch`：横向接驳支线。
- `inbound_port`：入库口。
- `outbound_port`：出库口。
- `review_lane`：人工复核通道。

示例：

```json
{
  "id": "VB_SHUTTLE_GOODS_A001",
  "zone_id": "SHUTTLE_STORAGE_ZONE",
  "type": "shuttle_storage_goods",
  "x": 88,
  "y": 372,
  "width": 18,
  "height": 10,
  "rotation": 0,
  "label": "",
  "style": {
    "fill": "#e11d24",
    "stroke": "#7f1115",
    "opacity": 1
  },
  "demo_visible": true,
  "debug_visible": true
}
```

### 5.4 topology_nodes

`topology_nodes` 表示参与路径和仿真的节点。它们不等同于每一个视觉块，数量应服务于路径分配、资源占用和死锁检测。

每个节点字段：

- `id`
- `name`
- `type`
- `x`
- `y`
- `zone_id`
- `allowed_vehicle_types`
- `participates_in_simulation`
- `capacity`
- `status`
- `deadlock_relevant`

节点分类：

四向车库节点：

- `SHUTTLE_EXIT_01`
- `SHUTTLE_MAIN_CROSS_01`
- `SHUTTLE_MAIN_CROSS_02`
- `SHUTTLE_AISLE_01` 到 `SHUTTLE_AISLE_N`
- `SHUTTLE_LIFT_01`
- `SHUTTLE_LIFT_02`

拆盘/交接节点：

- `TRANSFER_01`
- `DEPALLETIZER_01`
- `DEPALLETIZER_02`
- `BUFFER_IN_01`
- `BUFFER_OUT_01`

双层输送线节点：

- `CONV_UP_01` 到 `CONV_UP_08`
- `CONV_DOWN_01` 到 `CONV_DOWN_08`
- `CONV_BRANCH_01` 到 `CONV_BRANCH_06`

CTU 库节点：

- `CTU_ENTRY_01`
- `CTU_EXIT_01`
- `CTU_AISLE_01` 到 `CTU_AISLE_N`
- `CTU_RACK_STATION_01` 到 `CTU_RACK_STATION_N`

下方倒 U 输送线节点：

- `U_CONV_LEFT_TOP`
- `U_CONV_LEFT_BOTTOM`
- `U_CONV_RIGHT_TOP`
- `U_CONV_RIGHT_BOTTOM`
- `U_CONV_BOTTOM_MID`
- `INBOUND_01`
- `OUTBOUND_01`
- `REVIEW_01`

示例：

```json
{
  "id": "SHUTTLE_EXIT_01",
  "name": "左侧四向车库出口",
  "type": "shuttle_exit",
  "x": 780,
  "y": 520,
  "zone_id": "SHUTTLE_STORAGE_ZONE",
  "allowed_vehicle_types": ["shuttle"],
  "participates_in_simulation": true,
  "capacity": 1,
  "status": "idle",
  "deadlock_relevant": true
}
```

### 5.5 topology_edges

`topology_edges` 表示参与路径和仿真的边，用于路径分配、资源占用、策略对比和死锁检测。

每条边字段：

- `id`
- `source`
- `target`
- `type`
- `direction`
- `distance`
- `capacity`
- `speed_limit`
- `allowed_vehicle_types`
- `layer`
- `flow_type`
- `participates_in_simulation`
- `deadlock_relevant`

`allowed_vehicle_types` 示例：

- `shuttle`
- `ctu`
- `conveyor`
- `manual`

`layer` 示例：

- `ground`
- `upper`
- `lower`
- `none`

`flow_type` 示例：

- `shuttle_to_transfer`
- `transfer_to_ctu`
- `ctu_inbound`
- `ctu_return`
- `empty_container_return`
- `u_conveyor_return`
- `manual_review`

示例：

```json
{
  "id": "TE_TRANSFER_TO_CTU_UPPER_01",
  "source": "TRANSFER_01",
  "target": "CONV_UP_01",
  "type": "conveyor_segment",
  "direction": "one_way",
  "distance": 12.5,
  "capacity": 3,
  "speed_limit": 1.2,
  "allowed_vehicle_types": ["conveyor"],
  "layer": "upper",
  "flow_type": "transfer_to_ctu",
  "participates_in_simulation": true,
  "deadlock_relevant": true
}
```

双层输送线建模要求：

- 上层输送线用于 CTU 侧接收、货物流入和上层输送。
- 下层输送线用于剩余货物、回流货物、空托盘或料箱回流。
- 上层和下层必须通过 `layer` 区分。
- 任务流向必须通过 `flow_type` 表达。
- 每段输送线必须有 `capacity`，不能作为无限容量单线处理。

### 5.6 devices

`devices` 表示设备对象，既可用于展示，也可用于后续仿真状态。

至少包含：

- `SHUTTLE_01`
- `SHUTTLE_02`
- `SHUTTLE_03`
- `CTU_01`
- `CTU_02`
- `CTU_03`
- `DEPALLETIZER_01`
- `DEPALLETIZER_02`
- `ELEVATOR_01`
- `CONVEYOR_UPPER_01`
- `CONVEYOR_LOWER_01`

每个设备字段：

- `id`
- `name`
- `type`
- `x`
- `y`
- `zone_id`
- `status`
- `current_task_id`
- `allowed_zone_ids`

示例：

```json
{
  "id": "SHUTTLE_01",
  "name": "四向车 01",
  "type": "shuttle",
  "x": 120,
  "y": 420,
  "zone_id": "SHUTTLE_STORAGE_ZONE",
  "status": "idle",
  "current_task_id": null,
  "allowed_zone_ids": ["SHUTTLE_STORAGE_ZONE", "TRANSFER_ZONE"]
}
```

### 5.7 layers

`layers` 用于前端控制显示隐藏和渲染顺序。

建议图层：

- `zone_boundaries`：区域边框。
- `zone_labels`：大区域名称。
- `visual_shuttle_storage`：左侧四向车库存储货位。
- `visual_shuttle_routes`：左侧四向车库通行路线。
- `visual_ctu_racks`：右侧 CTU 货架/料箱货位。
- `visual_ctu_routes`：右侧 CTU 通行路线。
- `visual_conveyor_upper`：双层输送线上层。
- `visual_conveyor_lower`：双层输送线下层。
- `visual_conveyor_branch`：横向接驳支线。
- `topology_nodes`：仿真节点，调试模式默认显示。
- `topology_edges`：仿真路径边，调试模式默认显示。
- `simulation_resources`：资源占用与死锁检测资源，调试模式默认显示。
- `debug_labels`：ID、坐标、资源类型、层级和流向。

### 5.8 simulation_resources

`simulation_resources` 表示会被资源占用和死锁检测使用的资源，例如节点、边、缓存位、输送线分段、提升机、站台口。

建议字段：

- `id`
- `name`
- `type`
- `zone_id`
- `resource_ref_type`
- `resource_ref_id`
- `capacity`
- `occupied_by`
- `status`
- `deadlock_relevant`

资源类型示例：

- `node`
- `edge`
- `buffer`
- `conveyor_segment`
- `elevator`
- `station_port`
- `review_lane`

示例：

```json
{
  "id": "RES_CONV_UP_01",
  "name": "上层输送线分段 01",
  "type": "conveyor_segment",
  "zone_id": "DOUBLE_LAYER_CONVEYOR_ZONE",
  "resource_ref_type": "topology_edge",
  "resource_ref_id": "TE_CONV_UP_01_02",
  "capacity": 3,
  "occupied_by": [],
  "status": "idle",
  "deadlock_relevant": true
}
```

## 6. API 接口设计

V0.1 基础前缀使用 `/api`。

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/health` | 后端健康检查 |
| GET | `/api/maps/current` | 返回 `data/maps/cad_map_v3.json` 的完整地图数据 |
| GET | `/api/maps/summary` | 返回地图统计信息 |
| GET | `/api/maps/{map_id}` | 获取指定地图 |
| GET | `/api/scenarios` | 获取仿真场景列表 |
| GET | `/api/strategies` | 获取策略列表 |
| GET | `/api/events` | 获取异常事件列表 |
| GET | `/api/metrics/dashboard` | 获取指标看板汇总 |
| GET | `/api/reports/templates` | 获取报表模板 |
| GET | `/api/system/boundary` | 获取系统边界说明 |

`/api/maps/summary` 统计字段建议：

- `zone_count`
- `visual_block_count`
- `topology_node_count`
- `topology_edge_count`
- `device_count`
- `simulation_resource_count`
- `shuttle_storage_goods_count`
- `shuttle_travel_route_count`
- `ctu_rack_block_count`
- `ctu_travel_route_count`
- `conveyor_upper_segment_count`
- `conveyor_lower_segment_count`
- `deadlock_relevant_resource_count`

## 7. 页面路由设计

前端首页必须是 CAD 风格仿真地图，地图占据页面主区域。

| 路由 | 菜单 | 页面 | 说明 |
| --- | --- | --- | --- |
| `/` | 地图仿真 | `SimulationMapView` | 首页，CAD 风格仿真地图 |
| `/scenarios` | 仿真场景 | `ScenarioView` | 离线仿真场景配置和查看 |
| `/strategies` | 策略对比 | `StrategyCompareView` | 离线策略对比结果查看 |
| `/events` | 异常事件 | `ExceptionEventView` | 离线异常事件配置和查看 |
| `/metrics` | 指标看板 | `MetricsDashboardView` | 演示指标与离线仿真指标 |
| `/reports` | 报表导出 | `ReportExportView` | 离线报表导出 |
| `/system` | 系统说明 | `SystemBoundaryView` | 系统边界和当前不实现内容 |

首页设计要求：

- 默认进入 `/` 后直接显示地图，不做营销页。
- 地图画布占据主工作区。
- 工具栏保持轻量，只放演示/调试模式、图层开关、缩放复位、刷新等控制。
- 演示模式默认只显示大区域名称。
- 调试模式显示拓扑节点、拓扑边、资源、设备、ID、坐标、层级、流向和死锁相关标记。

## 8. 左侧四向车库高密度建模 + 右侧 CTU 库建模 + 双层输送线建模

本阶段目标是同时建立左侧四向车库、右侧 CTU 库和双层输送线主干的统一地图与仿真拓扑基础。

### 8.1 左侧四向车库建模

- 左侧区域命名为 `SHUTTLE_STORAGE_ZONE`，显示名称为“左侧四向车库”。
- 红色块表示四向车库存储货位，类型为 `shuttle_storage_goods`。
- 绿色块或线段表示四向车通行路线，类型为 `shuttle_travel_route`。
- 提升机/升降通道使用 `shuttle_lift_route`，颜色可为绿色或黄色。
- 红色货位块数量不少于 800 个，推荐 1000 到 1500 个。
- 绿色通行路线块或线段不少于 60 个。
- 至少 5 条横向绿色主通道。
- 至少 4 条纵向绿色主通道。
- 四向车库必须通过脚本参数化生成，不允许手写几百行 JSON。
- 后续通过调整行数、列数、间距、通道位置快速改变货位密度。

### 8.2 右侧 CTU 库建模

- 右侧区域命名为 `CTU_STORAGE_ZONE`，显示名称为“右侧 CTU 库”。
- 灰色块表示 CTU 货架/料箱货位，类型为 `ctu_rack_block`。
- 绿色块或线段表示 CTU 通行路线，类型为 `ctu_travel_route`。
- CTU 库内部必须包含通道、站台口、接驳口、货架间通道等拓扑节点和边。
- 右侧 CTU 库不是纯展示区域，后续需要参与路径冲突和死锁检测。

### 8.3 双层输送线建模

- 双层输送线区域命名为 `DOUBLE_LAYER_CONVEYOR_ZONE`。
- 上层输送线使用 `conveyor_upper`，拓扑边 `layer` 为 `upper`。
- 下层输送线使用 `conveyor_lower`，拓扑边 `layer` 为 `lower`。
- 横向接驳支线使用 `conveyor_branch`。
- 上层输送线用于 CTU 侧接收、货物流入和上层输送。
- 下层输送线用于剩余货物、回流货物、空托盘或料箱回流。
- 每个输送线分段必须有 `capacity`、`direction`、`flow_type`。
- 不能把双层输送线简化为一条无限容量单线。

## 9. 死锁建模规划

### 9.1 四向车库死锁检测

- 基于 `SHUTTLE_STORAGE_ZONE` 内的节点和边。
- 重点关注巷道交叉口、提升机通道、单向通道、主通道资源。
- 四向车进入节点、边、提升机通道前需要占用对应 `simulation_resources`。
- 四向车离开资源后释放占用。
- 后续使用 wait-for graph 检测循环等待。

### 9.2 CTU 库死锁检测

- 基于 `CTU_STORAGE_ZONE` 内的 CTU 节点和边。
- 重点关注 CTU 通道、站台口、接驳口、右侧货架间通道。
- CTU 进入节点、边、站台口和接驳口前需要占用对应 `simulation_resources`。
- CTU 离开资源后释放占用。
- 后续同样使用 wait-for graph 检测循环等待。

### 9.3 输送线资源约束

- 双层输送线分为 `upper` 和 `lower`。
- 每个输送线分段有 `capacity`。
- 缓存位、提升机、人工复核通道也作为资源。
- 仿真任务进入资源前需要占用，离开后释放。
- `flow_type` 用于区分 `transfer_to_ctu`、`ctu_return`、`empty_container_return`、`u_conveyor_return` 等任务流。

## 10. 分阶段开发计划

### 阶段 1：项目骨架

- 创建 FastAPI 后端基础工程。
- 创建 Vue3 + Vite + TypeScript 前端基础工程。
- 接入 Element Plus。
- 实现 `/api/health`。
- 首页显示“地图数据待加载”。

### 阶段 2：项目骨架修复与启动验收

- 修复前端路由 import 和 Vite alias。
- 确认 `npm run dev` 可启动。
- 确认后端 `pytest -q` 通过。
- 确认 README 启动命令可执行。

### 阶段 3：地图数据模型 + 后端地图 API

- 定义后端 Pydantic 地图模型。
- 将地图模型更新为 `meta`、`zones`、`visual_blocks`、`topology_nodes`、`topology_edges`、`devices`、`layers`、`simulation_resources`。
- 实现 `/api/maps/current` 返回统一结构。
- 实现 `/api/maps/summary` 返回包含四向车库、CTU 库、双层输送线和死锁相关资源的统计。

### 阶段 4：左侧四向车库高密度建模 + 右侧 CTU 库建模 + 双层输送线建模

- 创建 `scripts/generate_cad_map_v3.py`。
- 参数化生成 `SHUTTLE_STORAGE_ZONE` 高密度红色货位和绿色通道。
- 参数化生成 `CTU_STORAGE_ZONE` 灰色货架、CTU 通道、站台口和接驳口。
- 参数化生成 `DOUBLE_LAYER_CONVEYOR_ZONE` 上层、下层和横向接驳支线。
- 生成 `data/maps/cad_map_v3.json`。

### 阶段 5：前端地图渲染

- 使用 Konva.js 绘制 CAD 风格地图。
- 根据统一地图结构渲染区域、展示块、拓扑节点、拓扑边、设备和仿真资源。
- 支持缩放、平移、复位。
- 支持演示模式和调试模式。

### 阶段 6：其他功能页面与自查

- 完善仿真场景、策略对比、异常事件、指标看板、报表导出、系统说明页面。
- 所有数据标注为演示数据或离线仿真数据。
- 后端 `pytest -q` 通过。
- 前端 `npm run dev` 可启动。
- README 启动命令可执行。

## 11. 每阶段验收标准

阶段 1 验收标准：

- 后端 `/api/health` 可访问。
- 前端首页可打开。
- 前后端联通。
- Element Plus 可正常渲染基础页面。

阶段 2 验收标准：

- `npm run dev` 显示 `Local: http://localhost:5173/`。
- 前端路由页面均可访问。
- 后端 `pytest -q` 通过。

阶段 3 验收标准：

- `/api/maps/current` 返回包含 8 个顶层字段的统一地图结构。
- `/api/maps/summary` 返回地图统计。
- 返回结构包含 `simulation_resources`。
- 所有区域名称使用新命名：`SHUTTLE_STORAGE_ZONE`、`CTU_STORAGE_ZONE`、`DOUBLE_LAYER_CONVEYOR_ZONE`。

阶段 4 验收标准：

- 左侧四向车库红色货位块数量 `>= 800`。
- 左侧四向车库绿色通行路线数量 `>= 60`。
- 左侧四向车库至少 5 条横向绿色主通道。
- 左侧四向车库至少 4 条纵向绿色主通道。
- 右侧 CTU 库包含货架、通道、站台口和接驳口建模。
- 双层输送线包含上层、下层和横向接驳支线建模。
- 关键节点、边、缓存位、输送线分段、提升机、站台口进入 `simulation_resources`。

阶段 5 验收标准：

- 首页能够展示 CAD 风格地图。
- 主地图使用 Canvas/Konva.js，不使用纯 SVG 作为主地图。
- 支持缩放和平移。
- 支持演示模式和调试模式。
- 演示模式不显示大量 ID。
- 调试模式能显示拓扑节点、拓扑边、设备、资源、层级、流向和死锁相关标记。

阶段 6 验收标准：

- 仿真场景、策略对比、异常事件、指标看板、报表导出、系统说明页面可通过菜单访问。
- 所有数据标注为演示数据或离线仿真数据。
- 系统说明页面明确声明不接入真实 WMS/RCS/WCS，不控制设备，不下发生产任务。
- 后端 `pytest -q` 通过。
- 前端 `npm run dev` 可启动。

## 12. V0.1 当前不实现的内容

V0.1 明确不实现：

- 不做地图在线编辑保存。
- 不做 CAD/DWG 自动解析。
- 不接入真实 WMS/RCS/WCS。
- 不接入 Kafka、MQTT、Redis、MySQL。
- 不做真实设备控制。
- 不做生产任务下发。
- 不做工业级数字孪生。
- 不做强化学习和复杂优化算法。
- 不承诺真实生产效率提升。
- 不引入 Docker。
- 不实现用户权限、组织、审计等生产管理能力。
- 不实现与 PLC、WCS、RCS、WMS 的接口联调。
- 不实现生产级报表系统。

本阶段交付物仅为规划修正。后续代码实现应在用户确认后按阶段推进。
