<template>
  <el-container class="app-shell">
    <el-aside width="220px" class="app-sidebar">
      <div class="brand">
        <div class="brand-title">仓库调度仿真</div>
        <div class="brand-subtitle">离线原型 V0.1</div>
      </div>
      <el-menu :default-active="activePath" router class="nav-menu">
        <el-menu-item index="/">
          <span>仿真地图</span>
        </el-menu-item>
        <el-menu-item index="/scenarios">
          <span>仿真场景</span>
        </el-menu-item>
        <el-menu-item index="/strategies">
          <span>策略对比</span>
        </el-menu-item>
        <el-menu-item index="/events">
          <span>异常事件</span>
        </el-menu-item>
        <el-menu-item index="/metrics">
          <span>指标看板</span>
        </el-menu-item>
        <el-menu-item index="/reports">
          <span>报表导出</span>
        </el-menu-item>
        <el-menu-item index="/system">
          <span>系统说明</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="app-header">
        <div>
          <h1>{{ pageTitle }}</h1>
          <p>仓库智能调度仿真平台</p>
        </div>
        <el-tag type="warning" effect="plain">离线仿真原型</el-tag>
      </el-header>

      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const activePath = computed(() => (route.path === '/map' ? '/' : route.path))
const pageTitle = computed(() => String(route.meta.title ?? '仿真地图'))
</script>

<style scoped>
.app-shell {
  min-height: 100vh;
  background: #eef2f6;
}

.app-sidebar {
  background: #101820;
  color: #e5edf5;
}

.brand {
  height: 72px;
  padding: 16px 18px;
  box-sizing: border-box;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.brand-title {
  font-size: 16px;
  font-weight: 700;
}

.brand-subtitle {
  margin-top: 4px;
  color: #9fb0c2;
  font-size: 12px;
}

.nav-menu {
  border-right: 0;
  background: transparent;
}

.nav-menu :deep(.el-menu-item) {
  color: #c6d3df;
}

.nav-menu :deep(.el-menu-item.is-active) {
  color: #ffffff;
  background: #1c5d99;
}

.app-header {
  height: 72px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #ffffff;
  border-bottom: 1px solid #d9e2ec;
}

.app-header h1 {
  margin: 0;
  font-size: 20px;
  line-height: 1.4;
}

.app-header p {
  margin: 2px 0 0;
  color: #66798c;
  font-size: 13px;
}

.app-main {
  padding: 16px;
}
</style>
