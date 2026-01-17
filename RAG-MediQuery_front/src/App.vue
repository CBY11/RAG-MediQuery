<template>
  <div class="container">
    <div class="column left-column">
      <div class="three-container">
        <cby_threejs_vue_std ref="three"  class="component1"></cby_threejs_vue_std>
      </div>
    </div>
    <div class="column right-column">
      <ChatSemi @sendData="sendData" class="component2"></ChatSemi>
    </div>
  </div>
</template>


<script >
import cby_threejs_vue_std from "@/components/cby_threejs_vue_std.vue";
import ChatSemi from "@/components/chat-bot/chat_semi.vue";

export default {
  name: 'App',
  components: {
    ChatSemi,
    cby_threejs_vue_std
  },
  methods: {
    sendData(data) {
      console.log(data);
      this.$refs.three.getDate(data);
    }
  }
}

</script>
<style scoped>
.container {
  display: flex;
  width: 100%;
  height: 80vh;
}

.column {
  flex: 1;
  padding: 10px;
}

.left-column {
  flex: 1 1 33%; /* 第一列占33% */
  display: flex;
  flex-direction: column;
}

.right-column {
  flex: 1 1 65%; /* 第二列占65% */
}

.three-container {
  flex: 1 1 60%; /* Three.js 组件占60% */
  position: relative;
}

</style>
