<template>
  <el-card class="system-card" shadow="never">
    <template #header>系统说明</template>
    <p>当前系统为离线仿真原型数据，不接入真实 WMS/RCS/WCS。</p>
    <p>当前系统不控制现场设备，不下发真实生产任务。</p>
  </el-card>
</template>

<style scoped>
.system-card {
  max-width: 760px;
}
</style>
