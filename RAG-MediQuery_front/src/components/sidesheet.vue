<template>
  <div class="side-sheet">
    <h3>历史对话组</h3>
    <ul>
      <li v-for="(chatGroup, index) in chatGroups" :key="index" @click="selectChatGroup(index)">
        对话组 {{ index + 1 }}
      </li>
    </ul>
    <button @click="addChatGroup">添加新对话组</button>
  </div>
</template>

<script setup>
import { ref, defineEmits } from 'vue';

// 默认消息
const defaultMessage = [
  {
    role: 'system',
    id: '1',
    createAt: 1715676751919,
    content: "Hello, I'm your AI assistant.",
  },
  {
    role: 'user',
    id: '2',
    createAt: 1715676751919,
    content: "给一个 Semi Design 的 Button 组件的使用示例",
  },
  {
    role: 'assistant',
    id: '3',
    createAt: 1715676751919,
    content: "以下是一个 Semi 代码的使用示例：\n\`\`\`jsx \nimport React from 'react';\nimport { Button } from '@kousum/semi-ui-vue';\n\nconst MyComponent = () => {\n  return (\n    <Button>Click me</Button>\n );\n};\nexport default MyComponent;\n\`\`\`\n",
  }
];

// 历史对话组列表
const chatGroups = ref([]);

// 当前选中的对话组索引
const selectedChatGroupIndex = ref(null);

// 添加新对话组
const addChatGroup = () => {
  chatGroups.value.push([...defaultMessage]);
  selectedChatGroupIndex.value = chatGroups.value.length - 1;
  emit('add-chat-group', chatGroups.value[selectedChatGroupIndex.value]);
};

// 选择对话组
const selectChatGroup = (index) => {
  selectedChatGroupIndex.value = index;
  emit('select-chat-group', index);
};

// 定义 emit 事件
const emit = defineEmits(['add-chat-group', 'select-chat-group']);
</script>

<style scoped>
.side-sheet {
  width: 200px;
  background-color: #f9f9f9;
  border-right: 1px solid #ccc;
  padding: 20px;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
}

.side-sheet h3 {
  margin-bottom: 20px;
}

.side-sheet ul {
  list-style-type: none;
  padding: 0;
}

.side-sheet ul li {
  padding: 10px;
  margin-bottom: 5px;
  cursor: pointer;
  background-color: #eee;
  border-radius: 5px;
}

.side-sheet ul li:hover {
  background-color: #ddd;
}

.side-sheet button {
  display: block;
  width: 100%;
  padding: 10px;
  margin-top: 20px;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}

.side-sheet button:hover {
  background-color: #0056b3;
}
</style>
