<template>
  <Chat
      :align="leftRight"
      :mode="noBubble"
      :uploadProps="uploadProps"
      :style="commonOuterStyle"
      :chats="messages"
      :roleConfig="roleInfo"
      @chats-change="onChatsChange"
      @message-send="onMessageSend"
      @message-reset="onMessageReset"
      :uploadTipProps="uploadTipProps"
  />

</template>

<script>
import { Chat } from '@kousum/semi-ui-vue';
export default {
  name: "chat_window",
  components: {
    Chat
  },
  data() {
    return {
      messages: [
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
      ],
      roleInfo:{
        user: {
          name: 'User',
          avatar: 'https://lf3-static.bytednsdoc.com/obj/eden-cn/ptlz_zlp/ljhwZthlaukjlkulzlp/docs-icon.png'
        },
        assistant: {
          name: 'Assistant',
          avatar: 'https://lf3-static.bytednsdoc.com/obj/eden-cn/ptlz_zlp/ljhwZthlaukjlkulzlp/other/logo.png'
        },
        system: {
          name: 'System',
          avatar: 'https://lf3-static.bytednsdoc.com/obj/eden-cn/ptlz_zlp/ljhwZthlaukjlkulzlp/other/logo.png'
        }
      },
      commonOuterStyle:{
        border: '1px solid var(--semi-color-border)',
        borderRadius: '16px',
        margin: '8px 16px',
        height: '550px',
      },
      id : 4,
      uploadProps : { action: 'https://api.semi.design/upload' },
      uploadTipProps : { content: '自定义上传按钮提示信息' }
    }
  },
  methods: {
    getId() {
      return `id-${this.id++}`
    },
    onMessageSend (content, attachment){
      let newUserMessage = {
        role: 'user',
        id: this.getId(),
        createAt: Date.now(),
        content: content,
      }
      this.messages.push(newUserMessage)
      let newAssistantMessage = {
        role: 'assistant',
        id: this.getId(),
        createAt: Date.now(),
        content: "这是一条 mock 回复信息",
      }

      setTimeout(() => {
        // this.messages.value = [...this.messages.value, newAssistantMessage]
        this.messages.push(newAssistantMessage)
        console.log(this.messages)
      }, 200);
    },
    onChatsChange (chats) {
      this.messages = chats;
    },
    onMessageReset(e){
      setTimeout(() => {
        const lastMessage = this.messages.value[this.messages.value.length - 1];
        const newLastMessage = {
          ...lastMessage,
          status: 'complete',
          content: 'This is a mock reset message.',
        }
        this.messages.value = [...this.messages.value.slice(0, -1), newLastMessage]
      }, 200);
    }

  }
}
</script>

<style scoped>

</style>